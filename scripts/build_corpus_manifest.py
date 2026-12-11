#!/usr/bin/env python3
"""Build ClauseMap's auditable corpus manifest without changing source files."""

import csv
import hashlib
import json
import re
import zlib
from collections import defaultdict
from pathlib import Path
from typing import Optional


FIELDS = [
    "document_id", "file_name", "source_company", "document_title", "parties", "agreement_type",
    "agreement_subtype", "party_roles", "industry", "execution_status",
    "effective_date", "governing_law", "source_url", "retrieval_date",
    "document_nature", "amendment_or_version", "completeness_status", "word_count", "character_count",
    "source_file_hash_sha256",
    "extracted_text_hash_sha256", "extraction_status", "human_review_status",
    "provenance_cluster_id", "provenance_cluster_status", "extraction_pipeline_version",
    "canonical_text_status",
    "source_kind", "source_category_label", "practice_area", "sec_cik", "sec_accession",
    "sec_filing_form", "sec_filing_date", "sec_exhibit", "sec_filing_url",
    "duplicate_of_document_id", "audit_flags", "rights_redistribution_status",
]


def document_id(source_url: str) -> str:
    return "cm-" + hashlib.sha256(source_url.encode("utf-8")).hexdigest()[:16]


# Sources whose text is kept out of the repository (see validate_manifest.py).
LOCAL_ONLY_SOURCE_KINDS = {"canonical_web", "regulator_web"}


def read_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def document_body(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.DOTALL)
    text = re.sub(r"^\s*> Source text collected.*?\n", "", text, flags=re.DOTALL)
    return text.strip()


def normalized_hash(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text).strip().casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def extract_date(text: str) -> str:
    opening = re.sub(r"\s+", " ", text[:8_000])
    patterns = [
        r"(?:effective|entered into) as of\s+(?:the\s+)?([A-Z][a-z]+\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4})",
        r"dated as of\s+([A-Z][a-z]+\s+\d{1,2}(?:st|nd|rd|th)?,?\s+\d{4})",
        r"dated\s+(\d{1,2}(?:st|nd|rd|th)?\s+[A-Z][a-z]+\s+\d{4})",
    ]
    for pattern in patterns:
        match = re.search(pattern, opening, re.IGNORECASE)
        if match:
            return match.group(1)
    return "unknown"


def _compact(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip(" ,;:-")


def extract_parties(text: str) -> str:
    """Extract a conservative pair of party-name candidates from the opening recital."""
    opening = _compact(text[:15_000])
    marker = re.search(r"\b(?:by and between|entered into by and between|made by and between)\b", opening, re.IGNORECASE)
    if not marker:
        return "unknown"
    window = opening[marker.end():marker.end() + 2_500]
    suffix = (
        r"(?:Inc\.?|Incorporated|LLC|L\.L\.C\.?|Ltd\.?|Limited|Corporation|Corp\.?|"
        r"plc|PLC|SAS|S\.A\.?|B\.V\.?|N\.V\.?|L\.P\.?|AB|AG|GmbH|Co\.? Ltd\.?)"
    )
    candidates = []
    for match in re.finditer(rf"([A-Z][A-Za-z0-9&'’.,()/\- ]{{1,160}}?\b{suffix})\b", window):
        prefix = window[max(0, match.start() - 90):match.start()].casefold()
        if any(marker in prefix for marker in ("successor and assignee of", "formerly known as", "d/b/a", "doing business as")):
            continue
        candidate = _compact(match.group(1))
        # Discard recital prose that precedes the actual entity name.
        candidate = re.split(r"\b(?:between|and)\b", candidate, flags=re.IGNORECASE)[-1].strip()
        candidate = re.split(
            r",\s+(?:a|an|the)\s+(?:company|corporation|limited|professional|Delaware|California|Nevada|Florida|"
            r"New York|English|Japanese|French|Canadian|Utah|Michigan|Wyoming|South Carolina)\b",
            candidate,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0].strip()
        if re.search(r"\d{3,}|\bU\.S\.A\.?$", candidate, re.IGNORECASE):
            continue
        if any(term in candidate.casefold() for term in ("payment of", "amount actually", "warrant tranche")):
            continue
        if 3 <= len(candidate) <= 140 and candidate.casefold() not in {item.casefold() for item in candidates}:
            candidates.append(candidate)
        if len(candidates) == 2:
            break
    return " | ".join(candidates) if len(candidates) == 2 else "unknown"


_JURISDICTION_TAIL = re.compile(
    r"\s+(?:without|excluding|regardless|notwithstanding|and each|and any|applicable to|as applied|but excluding|"
    r"without giving|without reference|with venue|and construed|except|irrespective|as such|in effect|"
    r"as they|as it|that|which|shall|will|and the parties|and all|and not|other than|\(|unless|provided)\b|[.;:]",
    re.IGNORECASE,
)
_JURISDICTION_HEAD = re.compile(
    r"(?:State|Commonwealth|Province|Republic|Kingdom|District|Territory|Federal Republic|People's Republic|"
    r"Special Administrative Region|United|England|Scotland|Ireland|Northern Ireland|Hong Kong|Singapore|"
    r"[A-Z][A-Za-z'’.-]+)\b"
)
_NOT_A_JURISDICTION = {
    "any", "such", "its", "each", "that", "another", "this", "these", "those", "all", "said", "their", "his", "her",
    "our", "your", "one", "either", "both", "other", "applicable", "agreement", "section", "article", "party",
    "parties", "company", "licensor", "licensee", "seller", "buyer", "customer", "supplier", "jurisdiction",
    "country", "consumer", "consumers", "circumstances", "a", "an", "laws", "law", "contract",
}
# "... governed by and construed in accordance with the laws of X": the verbs come
# in many orders, so look for one of them followed, in the same sentence, by
# "the law(s) of X".
_GOVERNING_SENTENCE = re.compile(
    r"\b(?:governed|govern|governs|construed|interpreted|enforced)\b[^.;]{0,200}?"
    r"\b(?:internal\s+|substantive\s+|domestic\s+|local\s+)?laws?\s+(?:in force\s+)?(?:of|in)\s+(.{2,100})",
    re.IGNORECASE,
)
LAW_ADJECTIVES = {
    "english": "England and Wales", "indian": "India", "singapore": "Singapore", "singaporean": "Singapore",
    "hong kong": "Hong Kong", "australian": "Australia", "scots": "Scotland", "scottish": "Scotland",
    "irish": "Ireland", "german": "Germany", "swiss": "Switzerland", "french": "France", "dutch": "Netherlands",
    "japanese": "Japan", "israeli": "Israel", "canadian": "Canada", "new york": "New York", "delaware": "Delaware",
}
_ADJECTIVAL_LAW = re.compile(
    r"\b(?:governed|construed|interpreted)\b[^.;]{0,120}?\b(" + "|".join(LAW_ADJECTIVES) + r")\s+law\b",
    re.IGNORECASE,
)
_GOVERNING_HEADING = re.compile(r"\b(?:governing|applicable|choice of)\s+law\b", re.IGNORECASE)


def _clean_jurisdiction(value: str) -> Optional[str]:
    value = _JURISDICTION_TAIL.split(value, maxsplit=1)[0]
    value = _compact(value).strip(" ,\"“”'’")
    value = re.sub(r"^the\s+", "", value, flags=re.IGNORECASE)
    # Prefer the jurisdiction itself over trailing conflicts language.
    jurisdiction = re.match(
        r"((?:State|Commonwealth|Province) of [A-Z][A-Za-z ]+?)(?=,|\s+and the laws\b|$)", value, re.IGNORECASE
    )
    if jurisdiction:
        value = jurisdiction.group(1).strip()
    if not 2 <= len(value) <= 80:
        return None
    return _presentable_jurisdiction(value)


_KNOWN_HEAD = re.compile(
    r"(?:state|commonwealth|province|republic|kingdom|district|territory|federal republic|people['’]s republic|"
    r"special administrative region|united|england|scotland|ireland|northern ireland|hong kong|singapore)\b",
    re.IGNORECASE,
)


def _presentable_jurisdiction(value: str) -> Optional[str]:
    """Give a jurisdiction consistent capitals, or None if the phrase is not one."""
    words = value.split()
    if not words or value.startswith("["):
        return None
    if words[0].casefold().strip("'’") in _NOT_A_JURISDICTION or re.match(r"state (?:in|where|of incorporation)\b", value, re.IGNORECASE):
        return None
    if _KNOWN_HEAD.match(value):
        if value.isupper() or value[:1].islower():
            head = _KNOWN_HEAD.match(value).group(0)
            rest = value[len(head):]
            value = head.title() + (rest.title() if rest.isupper() else rest)
            value = re.sub(r"\b(Of|And|The)\b", lambda found: found.group(0).lower(), value)
            value = value[:1].upper() + value[1:]
    elif value[:1].islower():
        return None
    elif value.isupper():
        if len(words) > 3:
            return None
        value = value.title()
    return value if _JURISDICTION_HEAD.match(value) else None


def extract_governing_law(text: str) -> str:
    """Extract the jurisdiction phrase from an express governing-law formulation."""
    normalized = _compact(text).replace("U.S.", "US")
    patterns = [
        r"(?:shall be|is|will be)\s+(?:exclusively\s+)?governed by(?:,?\s+and construed(?: and enforced)?(?: in accordance)? with)?\s+the laws of\s+(.{2,100})",
        r"governed by and interpreted in accordance with\s+the laws of\s+(.{2,100})",
        r"construed and enforced in accordance with\s+the laws of\s+(.{2,100})",
    ]
    for pattern in patterns:
        match = re.search(pattern, normalized, re.IGNORECASE)
        if not match:
            continue
        value = match.group(1)
        value = re.split(
            r"\s+(?:without|excluding|regardless|notwithstanding|and each|and any|applicable to|as applied|but excluding|"
            r"without giving|without reference|with venue|and construed)\b|[.;]",
            value,
            maxsplit=1,
            flags=re.IGNORECASE,
        )[0]
        value = _compact(value)
        value = re.sub(r"^the\s+", "", value, flags=re.IGNORECASE)
        # Prefer the jurisdiction itself over trailing conflicts language.
        jurisdiction = re.match(
            r"((?:State|Commonwealth|Province) of [A-Z][A-Za-z ]+?)(?=,|\s+and the laws\b|$)",
            value,
        )
        if jurisdiction:
            value = jurisdiction.group(1).strip()
        if 2 <= len(value) <= 80:
            value = _presentable_jurisdiction(value)
            if value:
                return value

    # Other word orders. A clause under a "Governing Law" heading is the most
    # reliable, then any sentence that says the agreement is governed.
    candidates = []
    for match in _GOVERNING_SENTENCE.finditer(normalized):
        value = _clean_jurisdiction(match.group(1))
        if not value:
            continue
        under_heading = bool(_GOVERNING_HEADING.search(normalized[max(0, match.start() - 300):match.start()]))
        says_governed = "govern" in match.group(0)[:40].casefold() or "govern" in match.group(0).casefold()
        candidates.append((0 if under_heading else 1 if says_governed else 2, match.start(), value))
    if candidates:
        return min(candidates)[2]
    # "governed by English law": the law named by its adjective, the usual wording
    # in agreements drafted in England and much of the Commonwealth.
    adjectival = _ADJECTIVAL_LAW.search(normalized)
    if adjectival:
        return LAW_ADJECTIVES[adjectival.group(1).casefold()]
    return "unknown"


REGULATOR_SUBTYPES = [
    (r"\blisting agreement\b", "listing_agreement"),
    (r"\btripartite agreement\b", "tripartite_agreement"),
    (r"\brights and obligations\b|\baccount opening\b", "account_terms_rights_and_obligations"),
    (r"\btrust deed\b", "trust_deed"),
]


def regulator_subtype(title: str) -> str:
    for pattern, subtype in REGULATOR_SUBTYPES:
        if re.search(pattern, title, re.IGNORECASE):
            return subtype
    return "unknown"


# A conformed signature: "/s/" followed by a name, as in "By: /s/ Jane Doe".
CONFORMED_SIGNATURE = re.compile(r"(?<![\w/.])/[sS]/\s*[A-Z\[]")


def classify_document(source, body: str):
    if source.get("source_kind") == "canonical_web":
        return {
            "agreement_type": "online_service_terms",
            "agreement_subtype": source.get("agreement_type") or "unknown",
            "execution_status": "not_applicable_standard_terms",
            "amendment_or_version": "current_public_version_at_retrieval",
            "flags": ["standard_online_terms"],
        }

    if source.get("source_kind") == "regulator_web":
        return {
            "agreement_type": "regulator_standard_agreement",
            "agreement_subtype": regulator_subtype(source.get("document_title", "")),
            "execution_status": "not_applicable_standard_form",
            "amendment_or_version": "as_published_by_the_regulator",
            "flags": ["regulator_standard_form"],
        }

    opening = re.sub(r"\s+", " ", body[:8_000]).strip()
    title = source.get("document_title", "")
    # The exhibit opening is stronger evidence than a search-derived filing title.
    title_zone = opening[:3_000]
    fallback_zone = f"{title} {opening[:5_000]}"
    flags = ["sec_filing_exhibit"]
    agreement_type = "unknown"
    subtype = "unknown"
    amendment = "none_identified"

    if re.search(r"\bFORM OF\b", fallback_zone[:1_500], re.IGNORECASE) or "[Customer]" in opening[:2_000]:
        flags.append("possible_template_or_model_form")
    if re.search(
        r"\b(?:FIRST|SECOND|THIRD|FOURTH|FIFTH|SIXTH|SEVENTH|EIGHTH|NINTH|TENTH|\d+(?:ST|ND|RD|TH)?)\s+AMENDMENT TO\b|"
        r"\bAMENDMENT NO\.?\s*\d+\b|\bSUPPLEMENTAL AGREEMENT TO\b|\bAMENDED AND RESTATED (?:\w+ )?AMENDMENT TO\b",
        fallback_zone[:3_500],
        re.IGNORECASE,
    ):
        flags.append("possible_standalone_amendment")
        amendment = "possible_standalone_amendment"

    rules = [
        (r"\bRESELLER WARRANT\b", "warrant", "reseller_warrant"),
        (r"\bDEED OF NOVATION\b", "novation", "deed_of_novation"),
        (r"\bTERMINATION AGREEMENT\b", "termination_agreement", "termination_of_prior_agreement"),
        (r"\bEXCLUSIVE NEGOTIATION AGREEMENT\b", "negotiation_agreement", "exclusive_negotiation"),
        (r"\b(?:LETTER OF INTENT|MEMORANDUM OF UNDERSTANDING)\b", "preliminary_agreement", "letter_of_intent_or_mou"),
        (r"\bPURCHASE AND SALE AGREEMENT\b", "corporate_transaction", "purchase_and_sale"),
        (r"\bCHANNEL TRANSITION AGREEMENT\b", "sales_distribution", "channel_transition"),
        (r"\b(?:EXCLUSIVE )?DISTRIBUTION AND RESELLER AGREEMENT\b", "sales_distribution", "distribution_and_reseller"),
        (r"\bINTELLECTUAL PROPERTY MATTERS AGREEMENT\b", "technology_license", "intellectual_property_matters"),
        (r"\b(?:PATENT\s*(?:&|AND)\s*)?TECHNOLOGY LICEN[CS]E AGREEMENT\b", "technology_license", "technology_or_patent_license"),
        (r"\bMASTER FULFILLMENT SYSTEM ACQUISITION.{0,30}SOFTWARE LICEN[CS]E AGREEMENT\b", "technology_license", "software_and_system_acquisition"),
        (r"\bLICEN[CS]E,? DEVELOPMENT AND COMMERCIALIZATION AGREEMENT\b", "commercialization", "license_development_commercialization"),
        # Specific service and technology agreement names come before the generic
        # "services agreement" rule so that, for example, a hosting services agreement
        # is not recorded as a general services agreement.
        (r"\bSOFTWARE[- ]AS[- ]A[- ]SERVICE\b|\bSAAS\b.{0,20}AGREEMENT\b|\bMASTER SUBSCRIPTION AGREEMENT\b", "saas_cloud_data", "software_as_a_service"),
        (r"\bCLOUD (?:SERVICES )?AGREEMENT\b|\bHOSTING (?:SERVICES )?AGREEMENT\b|\bPLATFORM (?:SERVICES )?AGREEMENT\b", "saas_cloud_data", "cloud_hosting_platform"),
        (r"\bDATA (?:LICEN[CS]E|PROCESSING) AGREEMENT\b", "saas_cloud_data", "data_license_or_processing"),
        (r"\bSOFTWARE DEVELOPMENT AGREEMENT\b", "development_collaboration", "software_development"),
        (r"\bTRANSITION SERVICES AGREEMENT\b", "services", "transition_services"),
        (r"\bMASTER SERVICES? AGREEMENT\b", "services", "master_services"),
        (r"\b(?:PROFESSIONAL|MANAGED|SUPPORT|CONSULTING) SERVICES AGREEMENT\b|\bOUTSOURCING AGREEMENT\b", "services", "professional_or_outsourced_services"),
        (r"\b(?:LOGISTICS|TRANSPORTATION|WAREHOUS(?:E|ING)|TERMINAL|MAINTENANCE) (?:SERVICES )?AGREEMENT\b|\bFULFILLMENT AGREEMENT\b|\bOPERATIONS? AND MAINTENANCE AGREEMENT\b|\bTHROUGHPUT AGREEMENT\b", "logistics_operations", "logistics_operations_maintenance"),
        (r"\b(?:CO-?PROMOTION|CO-?MARKETING|MARKETING(?: SERVICES)?|SPONSORSHIP|REFERRAL|ADVERTISING|PROMOTION|ENDORSEMENT|SALES AGENCY|COMMERCIAL AGENCY) AGREEMENT\b", "marketing_promotion", "marketing_agency_promotion"),
        (r"\bSERVICES AGREEMENT\b", "services", "services"),
        (r"\bSOFTWARE LICEN[CS](?:E|ING) AGREEMENT\b", "technology_license", "software_license"),
        (r"\bJOINT VENTURE.{0,30}SOFTWARE LICEN[CS]E AGREEMENT\b", "technology_license", "joint_venture_software_license"),
        (r"\bMANUFACTURING AND SUPPLY AGREEMENT\b", "supply_manufacturing", "manufacturing_and_supply"),
        (r"\b(?:OFFTAKE )?SUPPLY AGREEMENT\b", "supply_manufacturing", "supply"),
        (r"\b(?:AUTHORIZED |INDIRECT )?RESELLER AGREEMENT\b", "sales_distribution", "reseller"),
        (r"\bDISTRIBUT(?:ION|OR) AGREEMENT\b", "sales_distribution", "distribution"),
        (r"\bCOMMERCIALIZATION AGREEMENT\b", "commercialization", "commercialization"),
        (r"\bAGREEMENT AND PLAN OF MERGER\b|\bMERGER AGREEMENT\b", "corporate_transaction", "merger"),
        (r"\bSTOCK PURCHASE AGREEMENT\b", "corporate_transaction", "stock_purchase"),
        (r"\bASSET PURCHASE AGREEMENT\b", "corporate_transaction", "asset_purchase"),
        # Agreement types added with the 2026-12 expansion. They sit after the original
        # rules so no previously classified document changes type.
        (r"\b(?:SHARE|MEMBERSHIP INTEREST) PURCHASE AGREEMENT\b", "corporate_transaction", "share_or_interest_purchase"),
        (r"\bJOINT VENTURE AGREEMENT\b|\bSTRATEGIC ALLIANCE AGREEMENT\b", "corporate_transaction", "joint_venture_or_alliance"),
        (r"\b(?:COLLABORATION|JOINT DEVELOPMENT|CO-?DEVELOPMENT|RESEARCH AND DEVELOPMENT|SPONSORED RESEARCH|RESEARCH|CLINICAL TRIAL)(?: AND LICEN[CS]E)? AGREEMENT\b", "development_collaboration", "research_development_collaboration"),
        (r"\bPOWER PURCHASE AGREEMENT\b|\bOFF-?TAKE AGREEMENT\b|\bTOLLING AGREEMENT\b|\bENERGY SERVICES AGREEMENT\b|\bINTERCONNECTION AGREEMENT\b", "energy_construction", "energy_offtake_tolling"),
        (r"\bENGINEERING, PROCUREMENT,? AND CONSTRUCTION\b|\bEPC (?:AGREEMENT|CONTRACT)\b|\bCONSTRUCTION (?:AGREEMENT|CONTRACT)\b|\bDESIGN-BUILD AGREEMENT\b", "energy_construction", "construction"),
        (r"\b(?:MUTUAL )?(?:NON-?DISCLOSURE|CONFIDENTIALITY|CONFIDENTIAL DISCLOSURE) AGREEMENT\b", "confidentiality_agreement", "non_disclosure"),
        (r"\b(?:TRADEMARK|BRAND|CONTENT) LICEN[CS]E AGREEMENT\b|\bPUBLISHING AGREEMENT\b", "brand_content_license", "trademark_brand_content_license"),
        (r"\b(?:MASTER )?FRANCHISE AGREEMENT\b", "brand_content_license", "franchise"),
        (r"\bEQUIPMENT (?:PURCHASE|LEASE|RENTAL|SUPPLY) AGREEMENT\b|\bMASTER EQUIPMENT LEASE\b|\bMASTER PURCHASE AGREEMENT\b", "equipment_purchase_lease", "equipment_purchase_or_lease"),
        (r"\b(?:CONTRACT )?MANUFACTURING AGREEMENT\b|\bPROCUREMENT AGREEMENT\b", "supply_manufacturing", "manufacturing_or_procurement"),
        (r"\bDEVELOPMENT AGREEMENT\b", "development_collaboration", "development"),
        (r"\bLICEN[CS]E AGREEMENT\b", "technology_license", "license"),
    ]
    # The agreement's own title comes first in the exhibit, so the earliest
    # match decides; a later match is usually a recital about another document
    # ("the parties signed a memorandum of understanding ..."). Rules listed
    # first win a tie, which keeps a specific title ahead of a generic one.
    for zone in (title_zone, fallback_zone):
        found = []
        for order, (pattern, candidate_type, candidate_subtype) in enumerate(rules):
            match = re.search(pattern, zone, re.IGNORECASE)
            if match:
                found.append((match.start(), order, candidate_type, candidate_subtype))
        if found:
            _, _, agreement_type, subtype = min(found)
            break

    # "/s/ Jane Doe" is how a filed copy shows that the original was signed. It is
    # stronger evidence of execution than any wording, and outweighs "Form of" in
    # the opening, which is often only the heading of an attached exhibit.
    if CONFORMED_SIGNATURE.search(body):
        flags.append("conformed_signature_present")
        if "possible_template_or_model_form" in flags:
            flags.remove("possible_template_or_model_form")
    if "possible_template_or_model_form" in flags:
        execution = "possible_template_or_model_form"
    elif "conformed_signature_present" in flags or re.search(
        r"\bEXECUTION (?:COPY|VERSION)\b|\bIN WITNESS WHEREOF\b|\bSIGNATURES? ON (?:THE )?FOLLOWING PAGE\b",
        body, re.IGNORECASE,
    ):
        execution = "appears_executed_unverified"
    else:
        execution = "unknown"
    return {
        "agreement_type": agreement_type,
        "agreement_subtype": subtype,
        "execution_status": execution,
        "amendment_or_version": amendment,
        "flags": flags,
    }


def document_nature(classification, source_kind: str) -> str:
    flags = set(classification["flags"])
    if source_kind == "canonical_web":
        return "standard_online_terms"
    if source_kind == "regulator_web":
        return "regulator_standard_form"
    if "possible_template_or_model_form" in flags:
        return "template_or_model_form_candidate"
    if "possible_standalone_amendment" in flags:
        return "amendment_or_supplement_candidate"
    if classification["execution_status"] == "appears_executed_unverified":
        return "executed_agreement_candidate"
    return "sec_filing_exhibit_unclassified"


SHINGLE_SAMPLE = 8


def shingle_set(text: str, size: int = 8, sample: int = SHINGLE_SAMPLE):
    """A deterministic one-in-`sample` subset of the text's hashed word shingles.

    Keeping every shingle of every document as word tuples needs gigabytes once the
    corpus holds a few thousand long agreements. Hashing each shingle and keeping
    those whose hash is divisible by `sample` gives an unbiased estimate of the same
    Jaccard similarity in a fraction of the memory. Short texts keep every shingle.
    """
    words = re.findall(r"[a-z0-9]+", text.casefold())
    count = max(0, len(words) - size + 1)
    if count < 400:
        sample = 1
    hashes = set()
    for index in range(count):
        value = zlib.crc32(" ".join(words[index:index + size]).encode("utf-8"))
        if value % sample == 0:
            hashes.add(value)
    return hashes


def find_duplicates(records, bodies):
    successful = [record for record in records if record["document_id"] in bodies]
    exact = {}
    duplicate_of = {}
    for record in successful:
        digest = record["extracted_text_hash_sha256"]
        if digest in exact:
            duplicate_of[record["document_id"]] = exact[digest]
        else:
            exact[digest] = record["document_id"]

    shingles = {record["document_id"]: shingle_set(bodies[record["document_id"]]) for record in successful}
    for index, left in enumerate(successful):
        if left["document_id"] in duplicate_of:
            continue
        left_body = bodies[left["document_id"]]
        for right in successful[index + 1:]:
            if right["document_id"] in duplicate_of:
                continue
            if left["source_category_label"] != right["source_category_label"]:
                continue
            right_body = bodies[right["document_id"]]
            ratio = len(left_body) / max(1, len(right_body))
            if not 0.85 <= ratio <= 1.15:
                continue
            union = shingles[left["document_id"]] | shingles[right["document_id"]]
            similarity = len(shingles[left["document_id"]] & shingles[right["document_id"]]) / max(1, len(union))
            if similarity >= 0.90:
                duplicate_of[right["document_id"]] = left["document_id"]
    return duplicate_of


def assign_provenance_clusters(records, duplicate_of):
    """Assign stable provisional clusters, grouping only detected duplicates."""
    def root(document):
        seen = set()
        while document in duplicate_of and document not in seen:
            seen.add(document)
            document = duplicate_of[document]
        return document

    groups = defaultdict(list)
    for record in records:
        if not record["extraction_status"].startswith("success"):
            continue
        groups[root(record["document_id"])].append(record["document_id"])
    for record in records:
        if not record["extraction_status"].startswith("success"):
            continue
        cluster_root = root(record["document_id"])
        record["provenance_cluster_id"] = "pc-" + cluster_root.removeprefix("cm-")
        record["provenance_cluster_status"] = (
            "machine_grouped_duplicate_unvalidated" if len(groups[cluster_root]) > 1
            else "machine_singleton_unvalidated"
        )


# The publisher's stated reuse terms, and where the full text is kept as a result.
# The reasoning and the dates the terms were checked are in docs/DATA_ACCESS.md.
RIGHTS_STATUS = {
    "sec_edgar": "sec_public_filing_free_to_reuse_per_sec_policy;full_text_in_repository_with_source_link",
    "regulator_web": "regulator_website_reuse_needs_permission_and_acknowledgement;full_text_local_only",
    "canonical_web": "publisher_copyright_web_page;full_text_local_only",
}
DEFAULT_RIGHTS_STATUS = "reuse_terms_not_recorded;full_text_local_only"


def category_settings(root: Path):
    """`{source category: its entry in corpus/categories.json}`."""
    path = root / "corpus/categories.json"
    if not path.is_file():
        return {}
    categories = json.loads(path.read_text(encoding="utf-8")).get("categories", [])
    return {item["id"]: item for item in categories}


def practice_areas(root: Path):
    """`{source category: practice area}` from the collection configuration.

    Every document carries the area of the category it was collected under, so that
    agreements from different areas of practice are never presented as one pool.
    """
    path = root / "corpus/categories.json"
    if not path.is_file():
        return {}
    categories = json.loads(path.read_text(encoding="utf-8")).get("categories", [])
    return {item["id"]: item.get("practice_area", "unknown") for item in categories}


def build(root: Path):
    registry = read_csv(root / "corpus/source_registry.csv")
    areas = practice_areas(root)
    settings = category_settings(root)
    collected = {
        (row["company"].casefold(), row["source_url"]): row
        for row in read_csv(root / "corpus/sources.csv")
    }
    records = []
    manifest_path = root / "corpus/manifest.csv"
    previous = {row["document_id"]: row for row in read_csv(manifest_path)} if manifest_path.is_file() else {}
    bodies = {}
    for source in registry:
        key = (source["company"].casefold(), source["source_url"])
        result = collected.get(key, {})
        status = result.get("collection_status") or "not_attempted"
        local_path = result.get("local_path", "")
        path = root / local_path if local_path else None
        body = document_body(path) if path and path.is_file() else ""
        doc_id = document_id(source["source_url"])
        if status == "success" and not body and source.get("source_kind") in LOCAL_ONLY_SOURCE_KINDS \
                and doc_id in previous:
            # A text kept out of the repository and not fetched on this computer (for
            # example in a fresh clone): keep what the manifest already records about it.
            records.append(previous[doc_id])
            continue
        if body:
            bodies[doc_id] = body
        classification = classify_document(source, body) if body or source.get("source_kind") == "canonical_web" else {
            "agreement_type": "unknown",
            "agreement_subtype": "unknown",
            "execution_status": "unknown",
            "amendment_or_version": "unknown",
            "flags": ["sec_filing_exhibit_not_collected"],
        }
        flags = list(classification["flags"])
        if body and re.search(r"confidential (?:information|portions?).{0,160}(?:omitted|excluded)|\[\*{2,}\]", body, re.IGNORECASE | re.DOTALL):
            flags.append("redacted_or_omitted_text")
        heading_count = len(re.findall(r"^#{1,6} ", body, re.MULTILINE))
        if body and heading_count == 0:
            flags.append("no_structured_markdown_headings")
        words = len(re.findall(r"\b\w+\b", body)) if body else 0
        if body and words < 1_000:
            flags.append("short_document_review_required")
        parties = extract_parties(body) if body and source.get("source_kind") == "sec_edgar" else "unknown"
        governing_law = extract_governing_law(body) if body else "unknown"
        if parties != "unknown":
            flags.append("parties_machine_extracted_unvalidated")
        if governing_law != "unknown":
            flags.append("governing_law_machine_extracted_unvalidated")
        elif body and settings.get(source.get("contract_category", ""), {}).get("default_governing_law"):
            # A form a national regulator prescribes for its own market has no
            # governing-law clause of its own; the law is that of the regulator.
            governing_law = settings[source["contract_category"]]["default_governing_law"]
            flags.append("governing_law_implied_by_source")
        if status == "success":
            completeness = "partially_redacted" if "redacted_or_omitted_text" in flags else "appears_complete_unverified"
            extraction = "success_needs_structure_review" if heading_count == 0 else "success"
        elif status in {"failed", "robots_denied"}:
            completeness = "unavailable"
            extraction = "failed"
        else:
            completeness = "not_collected"
            extraction = "not_attempted"
        retrieved = result.get("retrieved_at", "")
        retrieval_date = retrieved[:10] if retrieved else "unknown"
        record = {
            "document_id": doc_id,
            "file_name": path.name if path and path.is_file() else "unknown",
            "source_company": source.get("company") or "unknown",
            "document_title": source.get("document_title") or "unknown",
            "parties": parties,
            "agreement_type": classification["agreement_type"],
            "agreement_subtype": classification["agreement_subtype"],
            "party_roles": "unknown",
            "industry": "unknown",
            "execution_status": classification["execution_status"],
            "effective_date": extract_date(body) if body else "unknown",
            "governing_law": governing_law,
            "source_url": source["source_url"],
            "retrieval_date": retrieval_date,
            "document_nature": document_nature(classification, source.get("source_kind") or "unknown"),
            "amendment_or_version": classification["amendment_or_version"],
            "completeness_status": completeness,
            "word_count": str(words),
            "character_count": str(len(body)),
            "source_file_hash_sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path and path.is_file() else "unknown",
            "extracted_text_hash_sha256": normalized_hash(body) if body else "unknown",
            "extraction_status": extraction,
            "human_review_status": "not_human_validated",
            "provenance_cluster_id": "unknown",
            "provenance_cluster_status": "unassigned",
            "extraction_pipeline_version": "legacy_clean_html_v0_1" if body else "unknown",
            "canonical_text_status": "not_established",
            "source_kind": source.get("source_kind") or "unknown",
            "source_category_label": source.get("contract_category") or "unknown",
            "practice_area": areas.get(source.get("contract_category", ""), "unknown"),
            "sec_cik": source.get("sec_cik") or "unknown",
            "sec_accession": source.get("sec_accession") or "unknown",
            "sec_filing_form": source.get("sec_filing_form") or "unknown",
            "sec_filing_date": source.get("sec_filing_date") or "unknown",
            "sec_exhibit": source.get("sec_exhibit") or "unknown",
            "sec_filing_url": source.get("sec_filing_url") or "unknown",
            "duplicate_of_document_id": "none_identified",
            "audit_flags": ";".join(sorted(set(flags))) or "none_identified",
            "rights_redistribution_status": RIGHTS_STATUS.get(source.get("source_kind"), DEFAULT_RIGHTS_STATUS),
        }
        records.append(record)

    duplicate_of = find_duplicates(records, bodies)
    for record in records:
        if record["document_id"] in duplicate_of:
            record["duplicate_of_document_id"] = duplicate_of[record["document_id"]]
            record["audit_flags"] = ";".join(sorted(set(record["audit_flags"].split(";")) | {"near_or_exact_duplicate"}))
    assign_provenance_clusters(records, duplicate_of)
    return records


def main():
    root = Path(__file__).resolve().parents[1]
    records = build(root)
    output = root / "corpus/manifest.csv"
    temporary = output.with_suffix(".csv.tmp")
    with temporary.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    temporary.replace(output)
    print(f"Wrote {len(records)} corpus records to {output}")


if __name__ == "__main__":
    main()
