"""A small throwaway ClauseMap project for retrieval, pipeline and workbench tests.

The fixture is entirely fictional. It mirrors the layout `project_paths` expects so
the same code paths run against it as against the real corpus.
"""

import csv
import json
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from clausemap.index import build_index  # noqa: E402
from clausemap.pipeline import project_paths  # noqa: E402


ASSIGNMENT = (
    "\n\n20. ASSIGNMENT\n\nNeither party may assign this Agreement without the prior written consent of "
    "the other party, such consent not to be unreasonably withheld, conditioned or delayed."
)

# document_id, title, company, agreement type, source kind, execution status, law, cluster, liability text
DOCUMENTS = [
    (
        "exec-msa", "Master Services Agreement", "Acme Hosting Corp", "services", "sec_edgar",
        "executed", "Delaware", "cluster-acme",
        "9. LIMITATION OF LIABILITY\n\n9.1 Neither party shall be liable to the other for any indirect or "
        "consequential loss, or for any loss of profits or revenue.\n\n9.2 Each party's total aggregate liability "
        "under this Agreement shall not exceed the fees paid in the twelve months preceding the claim, except that "
        "liability for breach of confidentiality or data protection obligations shall not exceed three times those "
        "fees, and liability for gross negligence, wilful misconduct or the intellectual property indemnity is not "
        "limited.",
    ),
    (
        "exec-supply", "Supply Agreement", "Borealis Devices Inc", "supply", "sec_edgar",
        "appears_executed_unverified", "New York", "cluster-borealis",
        "14. LIMITATION OF LIABILITY\n\nIn no event shall Supplier's liability exceed the purchase price of the "
        "Products giving rise to the claim. Supplier shall not be liable for lost profits, loss of use or punitive "
        "damages, however caused, even if Supplier has been advised of the possibility of such damages.",
    ),
    (
        "unknown-license", "Software License Agreement", "Cinder Analytics Ltd", "software_license", "sec_edgar",
        "unknown", "California", "cluster-cinder",
        "11. LIMITATION OF LIABILITY\n\nLicensor's entire liability arising from this Agreement is limited to the "
        "licence fees paid by Licensee in the prior year. This limitation does not apply to Licensor's obligation "
        "to indemnify Licensee against third party infringement claims or to fraud.",
    ),
    (
        "online-terms", "Terms of Service", "Driftwood Cloud", "saas_terms", "canonical_web",
        "not_applicable_standard_terms", "California", "cluster-driftwood",
        "LIMITATION OF LIABILITY\n\nTo the maximum extent permitted by law, Driftwood will not be liable for any "
        "indirect or consequential damages, and its total liability for all claims will not exceed the amounts you "
        "paid for the service in the twelve months before the event giving rise to liability.",
    ),
    (
        "exec-msa-amended", "Amended Master Services Agreement", "Acme Hosting Corp", "services", "sec_edgar",
        "executed", "Delaware", "cluster-acme",
        "9. LIMITATION OF LIABILITY\n\nThe provider's aggregate liability is capped at two hundred percent of the "
        "annual charges. The cap excludes death or personal injury, breach of the confidentiality clause and any "
        "deliberate default, each of which remains recoverable in full by the customer.",
    ),
    (
        "no-liability", "Distribution Agreement", "Eastgate Foods LLC", "distribution", "sec_edgar",
        "executed", "Texas", "cluster-eastgate",
        "7. TERM\n\nThis Agreement begins on the Effective Date and continues for three years unless terminated "
        "earlier in accordance with its terms, and renews for successive one year periods thereafter.",
    ),
]

CLAUSE = (
    "12. LIMITATION OF LIABILITY\n\n12.1 Neither party shall be liable to the other for any indirect or "
    "consequential loss.\n\n12.2 Supplier's total aggregate liability under this Agreement shall not exceed the "
    "fees paid by Customer in the six months preceding the claim."
)

INTAKE = {
    "agreement_type": "services agreement",
    "represented_party": "Customer",
    "commercial_role": "customer",
    "governing_law": "Delaware",
    "preferred_outcome": (
        "cap of twelve months of fees with a higher cap for confidentiality and data protection breaches, "
        "and gross negligence and wilful misconduct uncapped"
    ),
    "acceptable_fallback": "twelve months of fees with confidentiality breaches uncapped",
    "precedent_policy": "executed_and_standard_terms",
}


def build_project(root):
    """Create the fixture project under `root` and return its `project_paths`."""
    root = Path(root)
    documents = root / "corpus/documents"
    documents.mkdir(parents=True)
    fields = [
        "document_id", "file_name", "source_company", "document_title", "agreement_type", "source_kind",
        "execution_status", "governing_law", "source_url", "source_file_hash_sha256",
        "provenance_cluster_id", "extraction_status", "duplicate_of_document_id",
    ]
    manifest = root / "corpus/manifest.csv"
    with manifest.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for document_id, title, company, kind, source, status, law, cluster, text in DOCUMENTS:
            (documents / f"{document_id}.md").write_text(text + ASSIGNMENT, encoding="utf-8")
            writer.writerow({
                "document_id": document_id, "file_name": f"{document_id}.md", "source_company": company,
                "document_title": title, "agreement_type": kind, "source_kind": source,
                "execution_status": status, "governing_law": law,
                "source_url": f"https://example.com/{document_id}", "source_file_hash_sha256": f"hash-{document_id}",
                "provenance_cluster_id": cluster, "extraction_status": "success", "duplicate_of_document_id": "",
            })
    shutil.copytree(ROOT / "taxonomy", root / "taxonomy")
    shutil.copytree(ROOT / "schemas", root / "schemas")
    paths = project_paths(root)
    build_index(
        root, manifest, paths["taxonomy"], paths["cues"], paths["database"],
        root / "corpus/spans.jsonl", root / "corpus/canonical", paths["coverage"],
    )
    return paths


def model_reply(pool, quotes, revision=None, extra_precedents=()):
    """A well-formed model reply citing `quotes` (`{document_id: quote}`) from `pool`."""
    by_document = {candidate["document_id"]: candidate for candidate in pool["candidates"]}
    precedents = [
        {
            "span_id": by_document[document_id]["span_id"], "quote": quote,
            "comparability_explanation": "Filed services agreement with a tiered cap.",
            "material_differences": "Different parties and fee model.",
            "confidence": "medium", "caveats": ["Execution status is machine-extracted."],
            "orientation_components": [{
                "issue": "cap amount", "orientation": "mutual",
                "textual_basis": "Each party's total aggregate liability",
                "alignment_with_confirmed_position": "Twelve months of fees matches the preferred outcome.",
            }],
        }
        for document_id, quote in quotes.items()
    ]
    precedents.extend(extra_precedents)
    cited = [precedent["span_id"] for precedent in precedents]
    return json.dumps({
        "current_provision_summary": "A six month fee cap that protects Supplier.",
        "precedents": precedents,
        "abstention_reason": "",
        "drafting_alternatives": {
            "preferred_position": {"text": "Twelve month cap with a super-cap.", "supporting_span_ids": cited},
            "moderate_fallback": {"text": "Twelve month cap, confidentiality uncapped.", "supporting_span_ids": []},
            "minimal_amendment": {"text": "Replace six months with twelve months.", "supporting_span_ids": []},
        },
        "adaptation": {
            "selected_precedent_span_id": cited[0] if cited else "",
            "proposed_revision": revision or CLAUSE.replace("six months", "twelve months"),
            "drafting_rationale": "Aligns the look-back period with the cited precedent.",
            "negotiation_notes": "Expect pushback on the super-cap multiple.",
        },
        "human_review_flags": ["Confirm the fee definition."],
        "assumptions": ["Fees are paid annually."],
        "limitations": "Machine-generated negotiation support, not legal advice.",
    })
