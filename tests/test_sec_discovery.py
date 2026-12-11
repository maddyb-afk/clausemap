import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import discover_sec_contracts  # noqa: E402
from discover_sec_contracts import (  # noqa: E402
    classify_text,
    company_name,
    extract_accession,
    extract_cik,
    extract_hit_document,
    hit_exhibit_type_allowed,
    infer_title,
    opening_exclusion_reason,
    parse_filing_index,
    title_exclusion_reason,
    title_matches,
    valid_user_agent,
)
from audit_sec_candidates import audit, read_reviewed  # noqa: E402
from shard_sec_candidates import carry_rejections, merge, split  # noqa: E402


class SecDiscoveryTests(unittest.TestCase):
    def test_user_agent_requires_name_and_email(self):
        self.assertTrue(valid_user_agent("ClauseMap maintainer@example.com"))
        self.assertFalse(valid_user_agent("maintainer@example.com"))
        self.assertFalse(valid_user_agent("DealBrief"))

    def test_extracts_hit_metadata(self):
        hit = {
            "_id": "0001234567-26-000001:example.htm",
            "_source": {
                "ciks": ["0001234567"],
                "display_names": ["Example Corp. (CIK 0001234567)"],
            },
        }
        self.assertEqual(extract_accession(hit), "0001234567-26-000001")
        self.assertEqual(extract_cik(hit), "1234567")
        self.assertEqual(company_name(hit), "Example Corp.")
        self.assertEqual(extract_hit_document(hit), "example.htm")

    def test_parses_only_exhibit_10_documents(self):
        html = b"""
        <table class="tableFile">
          <tr><td>1</td><td>Supply Agreement</td><td><a href="supply.htm">supply.htm</a></td><td>EX-10.1</td><td>10 KB</td></tr>
          <tr><td>2</td><td>Press release</td><td><a href="release.htm">release.htm</a></td><td>EX-99.1</td><td>5 KB</td></tr>
        </table>
        """
        rows = parse_filing_index(html, "https://www.sec.gov/Archives/example-index.html")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["type"], "EX-10.1")
        self.assertEqual(rows[0]["url"], "https://www.sec.gov/Archives/supply.htm")

    def test_corporate_category_can_include_exhibit_2(self):
        html = b"""
        <table class="tableFile">
          <tr><td>1</td><td>Merger Agreement</td><td><a href="merger.htm">merger.htm</a></td><td>EX-2.1</td><td>50 KB</td></tr>
          <tr><td>2</td><td>Other Contract</td><td><a href="other.htm">other.htm</a></td><td>EX-10.1</td><td>20 KB</td></tr>
        </table>
        """
        rows = parse_filing_index(
            html,
            "https://www.sec.gov/Archives/example-index.html",
            ("EX-2", "EX-10"),
        )
        self.assertEqual([row["type"] for row in rows], ["EX-2.1", "EX-10.1"])

    def test_category_match_is_phrase_based(self):
        category = {"match_phrases": ["supply agreement"]}
        self.assertTrue(classify_text(category, "", "This Supply Agreement is made on January 1."))
        self.assertFalse(classify_text(category, "", "The supplier may provide products."))

    def test_rejects_standalone_amendments_and_deep_mentions(self):
        category = {"match_phrases": ["software license agreement"]}
        self.assertFalse(classify_text(
            category,
            "Second Amendment to Credit Agreement",
            "Software License Agreement " + ("terms " * 2_000),
        ))
        self.assertFalse(classify_text(
            category,
            "Credit Agreement",
            ("credit terms " * 600) + "Software License Agreement",
        ))
        self.assertTrue(classify_text(
            category,
            "Amended and Restated Software License Agreement",
            "Amended and Restated Software License Agreement",
        ))

    def test_title_must_match_category(self):
        category = {"title_phrases": ["license agreement"]}
        self.assertTrue(title_matches(category, "Exclusive Software License Agreement"))
        self.assertFalse(title_matches(category, "Distribution Agreement"))

    def test_title_exclusions_are_narrow(self):
        sales = {"id": "sales_distribution_commercialization"}
        supply = {"id": "supply_procurement_manufacturing"}
        self.assertIn("securities", title_exclusion_reason(sales, "Amended and Restated Equity Distribution Agreement"))
        self.assertIn("standalone amendment", title_exclusion_reason(supply, "3 TO AMENDED AND RESTATED SUPPLY AGREEMENT"))
        self.assertIn("standalone amendment", title_exclusion_reason(supply, "Second Amendment to Supply Agreement"))
        self.assertIsNone(title_exclusion_reason(supply, "Amended and Restated Supply Agreement"))

    def test_other_document_types_are_screened_from_commercial_categories(self):
        services = {"id": "services_outsourcing"}
        for title, reason in (
            ("Placement Agency Agreement", "securities"),
            ("At-The-Market Sales Agreement", "securities"),
            ("Loan and Security Agreement", "financing"),
            ("Executive Employment Agreement", "employment"),
            ("Confidentiality and Non-Competition Agreement", "employment"),
            ("Investment Advisory Services Agreement", "fund or trust"),
            ("Real Estate Development Agreement", "real estate"),
        ):
            self.assertIn(reason, title_exclusion_reason(services, title), title)
        for title in (
            "Master Services Agreement", "Transition Services Agreement", "Mutual Non-Disclosure Agreement",
            "Collaboration and License Agreement", "Power Purchase Agreement", "Asset Purchase Agreement",
            "Stock Purchase Agreement", "Data Processing Agreement", "Amended and Restated Supply Agreement",
        ):
            self.assertIsNone(title_exclusion_reason(services, title), title)

    def test_opening_must_show_a_complete_agreement_of_the_searched_type(self):
        supply = {"id": "supply_procurement_manufacturing", "label": "Supply agreements",
                  "title_phrases": ["supply agreement"]}
        legend = "EX-10.1 2 ex101.htm Exhibit 10.1 CERTAIN INFORMATION HAS BEEN OMITTED BECAUSE IT IS NOT MATERIAL. "
        tail = " The Supplier shall supply the Products." * 40
        for opening in (
            "SUPPLY AGREEMENT This Supply Agreement (this \"Agreement\") is made between Seller and Buyer.",
            "AMENDED AND RESTATED SUPPLY AGREEMENT This Amended and Restated Supply Agreement (this \"Agreement\") "
            "replaces the Supply Agreement dated 2019, as amended by the First Amendment to Supply Agreement.",
            "MASTER SUPPLY AGREEMENT between Seller and Buyer TABLE OF CONTENTS 1. Definitions 2. Supply "
            "12. Term and Termination 12.1 Termination of this Agreement",
        ):
            self.assertIsNone(opening_exclusion_reason(legend + opening + tail, supply), opening)
        for opening, reason in (
            ("SEVENTH AMENDMENT TO AMENDED AND RESTATED SUPPLY AGREEMENT This Seventh Amendment", "amendment"),
            ("Amendment No. 2 to the Supply Agreement This Amendment No. 2", "amendment"),
            ("TERMINATION AGREEMENT This Termination Agreement ends the Supply Agreement", "termination"),
            ("SETTLEMENT AGREEMENT AND RELEASE The parties to the Supply Agreement agree", "termination or settlement"),
            ("ASSIGNMENT AND ASSUMPTION AGREEMENT of the Supply Agreement", "assignment"),
            ("STATEMENT OF WORK #2 under the Supply Agreement", "order under another agreement"),
            ("Re: Side Letter to Supply Agreement Dear Sirs", "letter"),
            ("LOAN AGREEMENT between Lender and Borrower, who is party to a Supply Agreement", "financing"),
            ("Dear Tom: We are pleased to offer you employment. You must honour the Supply Agreement.", "letter"),
            ("PROMISSORY NOTE FOR VALUE RECEIVED the maker, a party to the Supply Agreement, promises", "note"),
            ("News Release: Company signs Supply Agreement with major customer", "announcement"),
            ("TAX MATTERS AGREEMENT between Parent and SpinCo dated as of January 1", "does not name"),
            ("LICENSE AGREEMENT This License Agreement (this \"Agreement\") is made between Licensor and "
             "Licensee. WHEREAS the parties also entered into a Supply Agreement", "does not name"),
        ):
            self.assertIn(reason, opening_exclusion_reason(legend + opening + tail, supply) or "", opening)
        # Without a category only the partial-document screens apply.
        self.assertIsNone(opening_exclusion_reason("TAX MATTERS AGREEMENT between Parent and SpinCo"))
        self.assertIn("amendment", opening_exclusion_reason("FIRST AMENDMENT TO LICENSE AGREEMENT"))

    def test_audit_rejects_refiles_and_reads_collected_documents(self):
        categories = [
            {"id": "supply_procurement_manufacturing", "label": "Supply agreements",
             "title_phrases": ["supply agreement"]},
            {"id": "services_outsourcing", "label": "Services agreements",
             "title_phrases": ["transition services agreement", "services agreement"]},
        ]
        bodies = {
            "https://sec.example/supply.htm": "SUPPLY AGREEMENT This Supply Agreement is made between A and B.",
            "https://sec.example/amendment.htm": "FIRST AMENDMENT TO SUPPLY AGREEMENT This First Amendment",
            "https://sec.example/tsa.htm": "TRANSITION SERVICES AGREEMENT by and between A and B. Dated 2022.",
            "https://sec.example/loan.htm": "LOAN AGREEMENT The Borrower is party to a Supply Agreement.",
        }

        class Cache:
            def load(self, url):
                return mock.Mock(body=bodies[url].encode()) if url in bodies else None

        with tempfile.TemporaryDirectory() as directory:
            older = Path(directory) / "older.md"
            older.write_text(
                "---\ncompany: \"Old Co\"\n---\n\n> Source text collected from the public URL above.\n\n"
                "Exhibit 10.2 TERMINATION AGREEMENT This Termination Agreement ends the Supply Agreement.\n",
                encoding="utf-8",
            )
            rows = [
                {"contract_category": "supply_procurement_manufacturing", "document_title": "Supply Agreement",
                 "source_url": url, "selection_status": "selected_auto_unvalidated", "exclusion_reason": ""}
                for url in list(bodies) + ["https://sec.example/older.htm", "https://sec.example/unseen.htm"]
            ]
            rejected, refiled = audit(rows, categories, Cache(), {"https://sec.example/older.htm": older})
        by_url = {row["source_url"].rsplit("/", 1)[1]: row for row in rows}
        self.assertEqual((rejected, refiled), (3, 1))
        self.assertEqual(by_url["supply.htm"]["selection_status"], "selected_auto_unvalidated")
        self.assertIn("amendment", by_url["amendment.htm"]["exclusion_reason"])
        self.assertIn("financing", by_url["loan.htm"]["exclusion_reason"])
        self.assertIn("termination", by_url["older.md".replace(".md", ".htm")]["exclusion_reason"])
        self.assertEqual(by_url["tsa.htm"]["contract_category"], "services_outsourcing")
        self.assertEqual(by_url["tsa.htm"]["document_title"], "Transition Services Agreement")
        self.assertEqual(by_url["tsa.htm"]["selection_status"], "selected_auto_unvalidated")
        # An exhibit that cannot be read is left alone rather than guessed at.
        self.assertEqual(by_url["unseen.htm"]["selection_status"], "selected_auto_unvalidated")

    def test_dealer_agreements_for_selling_securities_are_not_commercial_dealer_agreements(self):
        category = {"id": "sales_distribution_commercialization", "label": "Sales and distribution",
                    "title_phrases": ["dealer agreement", "distribution agreement"]}
        for opening in (
            "Commercial Paper Dealer Agreement 4(a)(2) Program Between: Acme Inc., as Issuer and",
            "MANAGING BROKER-DEALER AGREEMENT This Managing Broker-Dealer Agreement is made",
            "FORM OF SELECTED DEALER AGREEMENT WITH CAREY FINANCIAL, LLC To:",
            "FORM OF PARTICIPATING DEALER AGREEMENT 6,000,000 Shares of Series B Preferred Stock",
            "Broker-Dealer Agreement This agreement (together with exhibits and schedules)",
            "TAX DISTRIBUTION AGREEMENT dated as of May 10, 2011",
            "$10,000,000 PULASKI FINANCIAL CORP. COMMON STOCK PAR VALUE $0.01 PER SHARE DISTRIBUTION AGREEMENT",
        ):
            with self.subTest(opening=opening):
                self.assertIn("not a commercial contract", opening_exclusion_reason(opening, category) or "")
        for opening in (
            "DEALER AGREEMENT Between XZERES WIND CORP. and [DEALER] Dated",
            "AMENDED AND RESTATED SALES DEALER AGREEMENT This Amended and Restated Sales Dealer Agreement",
        ):
            with self.subTest(opening=opening):
                self.assertIsNone(opening_exclusion_reason(opening, category))

    def test_a_licence_granted_to_settle_a_lawsuit_is_screened_out(self):
        category = {"id": "ip_technology_licenses", "label": "Licences",
                    "title_phrases": ["patent license agreement", "license agreement"]}
        opening = "SETTLEMENT AND PATENT LICENSE AGREEMENT This Settlement and Patent License Agreement is entered into"
        self.assertIn("settlement of a dispute", opening_exclusion_reason(opening, category) or "")
        self.assertIsNone(opening_exclusion_reason(
            "PATENT LICENSE AGREEMENT This Patent License Agreement is entered into; settlement and payment terms follow",
            category))

    def test_capital_maintenance_is_not_maintenance(self):
        category = {"id": "logistics_operations_maintenance", "label": "Logistics and maintenance",
                    "title_phrases": ["maintenance agreement"]}
        for opening in ("CAPITAL MAINTENANCE AGREEMENT This Capital Maintenance Agreement is made",
                        "CAPITAL AND LIQUIDITY MAINTENANCE AGREEMENT This Agreement",
                        "NET WORTH MAINTENANCE AGREEMENT This Net Worth Maintenance Agreement"):
            self.assertIn("capital maintenance", opening_exclusion_reason(opening, category) or "", opening)
        self.assertIsNone(opening_exclusion_reason("FLEET MAINTENANCE AGREEMENT This Fleet Maintenance Agreement", category))

    def test_reviewed_decisions_exclude_and_refile_with_a_recorded_reason(self):
        categories = [
            {"id": "equipment_purchase_lease", "label": "Equipment agreements",
             "title_phrases": ["master purchase agreement"]},
            {"id": "logistics_operations_maintenance", "label": "Logistics agreements",
             "title_phrases": ["maintenance agreement"]},
            {"id": "services_outsourcing", "label": "Services agreements", "title_phrases": ["services agreement"]},
        ]
        header = "source_url,company,document_title,filed_as,decision,refile_category,reason,reviewed_on,review_basis\n"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reviewed.csv"
            path.write_text(
                header
                + "https://sec.example/crypto.htm,Coin Co,Master Purchase Agreement,equipment_purchase_lease,exclude,,"
                  "purchase of digital assets not equipment,2026-12-11,opening read\n"
                + "https://sec.example/site.htm,Tower Co,Maintenance Agreement,logistics_operations_maintenance,refile,"
                  "services_outsourcing,site services agreement,2026-12-11,opening read\n",
                encoding="utf-8",
            )
            reviewed = read_reviewed(path, {category["id"] for category in categories})
            for bad in ("https://sec.example/x.htm,,,,drop,,because,2026-12-11,\n",
                        "https://sec.example/x.htm,,,,exclude,,,2026-12-11,\n",
                        "https://sec.example/x.htm,,,,refile,no_such_category,because,2026-12-11,\n"):
                path.write_text(header + bad, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_reviewed(path, {category["id"] for category in categories})
        rows = [
            {"contract_category": "equipment_purchase_lease", "document_title": "Master Purchase Agreement",
             "source_url": "https://sec.example/crypto.htm", "selection_status": "selected_auto_unvalidated",
             "exclusion_reason": ""},
            {"contract_category": "logistics_operations_maintenance", "document_title": "Maintenance Agreement",
             "source_url": "https://sec.example/site.htm", "selection_status": "selected_auto_unvalidated",
             "exclusion_reason": ""},
        ]
        self.assertEqual(audit(rows, categories, reviewed=reviewed), (1, 1))
        self.assertEqual(rows[0]["selection_status"], "rejected")
        self.assertEqual(rows[0]["exclusion_reason"], "reviewed 2026-12-11: purchase of digital assets not equipment")
        self.assertEqual(rows[1]["contract_category"], "services_outsourcing")
        self.assertEqual(rows[1]["agreement_type"], "Services agreements")
        self.assertEqual(rows[1]["selection_status"], "selected_auto_unvalidated")
        # Running it again changes nothing.
        self.assertEqual(audit(rows, categories, reviewed=reviewed), (0, 0))

    def test_search_hits_outside_the_wanted_exhibit_types_are_skipped_early(self):
        self.assertTrue(hit_exhibit_type_allowed({"_source": {"file_type": "EX-10.25"}}, ("EX-10",)))
        self.assertTrue(hit_exhibit_type_allowed({"_source": {"file_type": "ex-2.1"}}, ("EX-2", "EX-10")))
        self.assertFalse(hit_exhibit_type_allowed({"_source": {"file_type": "8-K"}}, ("EX-10",)))
        self.assertFalse(hit_exhibit_type_allowed({"_source": {"file_type": "EX-99.1"}}, ("EX-10",)))
        self.assertTrue(hit_exhibit_type_allowed({"_source": {}}, ("EX-10",)))

    def test_title_can_be_inferred_from_a_newer_category(self):
        category = {"title_phrases": ["services agreement", "master services agreement"]}
        opening = "Exhibit 10.4. MASTER SERVICES AGREEMENT. This agreement is made between the parties."
        self.assertIn("MASTER SERVICES AGREEMENT", infer_title("EX-10.4", opening, "EX-10.4", category))
        self.assertEqual(infer_title("EX-10.4", "No title here. " * 20, "EX-10.4", category), "Material Contract (EX-10.4)")
        self.assertEqual(infer_title("Hosting Agreement", opening, "EX-10.4", category), "Hosting Agreement")

    def test_shards_round_trip_without_losing_or_repeating_candidates(self):
        rows = [
            {"contract_category": "a", "source_url": "u1", "discovery_content_sha256": "h1", "company": "One"},
            {"contract_category": "b", "source_url": "u2", "discovery_content_sha256": "h2", "company": "Two"},
        ]
        shards = split(rows, ["a", "b", "c"])
        self.assertEqual({key: len(value) for key, value in shards.items()}, {"a": 1, "b": 1, "c": 0})
        shards["c"].append({"contract_category": "c", "source_url": "u3", "discovery_content_sha256": "h3"})
        shards["c"].append({"contract_category": "c", "source_url": "u1", "discovery_content_sha256": "h1"})
        shards["b"].append({"contract_category": "b", "source_url": "u4", "discovery_content_sha256": "h3"})
        merged = merge(shards, ["a", "b", "c"])
        self.assertEqual([row["source_url"] for row in merged], ["u1", "u2", "u4"])
        self.assertEqual(merged[0]["company"], "One")
        self.assertEqual(merged[2]["contract_category"], "b")

    def test_discovery_loop_accepts_screens_and_resumes_without_real_requests(self):
        body = ("MASTER SERVICES AGREEMENT This Master Services Agreement is made between the parties. "
                + "The provider shall perform the services described in each statement of work. " * 90)

        def hit(accession, document, company, file_type):
            return {"_id": f"{accession}:{document}", "_source": {
                "ciks": ["0000000042"], "display_names": [f"{company}  (CIK 0000000042)"],
                "form": "8-K", "file_date": "2025-03-01", "file_type": file_type, "adsh": accession,
            }}

        def index(description, document, exhibit_type="EX-10.1"):
            return (f'<table class="tableFile"><tr><td>2</td><td>{description}</td>'
                    f'<td><a href="{document}">{document}</a></td><td>{exhibit_type}</td><td>90 KB</td></tr></table>').encode()

        hits = [
            hit("0000000042-25-000001", "msa.htm", "Alpha Corp", "EX-10.1"),
            hit("0000000042-25-000002", "body.htm", "Beta Corp", "8-K"),            # not an exhibit: skipped early
            hit("0000000042-25-000003", "employ.htm", "Gamma Corp", "EX-10.2"),      # employment title: screened
            hit("0000000042-25-000004", "msa2.htm", "Alpha Corp", "EX-10.1"),       # same company: skipped
            hit("0000000042-25-000005", "msa3.htm", "Delta Corp", "EX-10.3"),
        ]
        requested = []

        class StubClient:
            def __init__(self, *args, **kwargs):
                pass

            def get(self, url):
                requested.append(url)
                if "efts.sec.gov" in url:
                    return json.dumps({"hits": {"hits": hits if "from=0" in url else []}}).encode(), url
                if url.endswith("000001-index.html"):
                    return index("Master Services Agreement", "msa.htm"), url
                if url.endswith("000003-index.html"):
                    return index("Employment Services Agreement", "employ.htm", "EX-10.2"), url
                if url.endswith("000005-index.html"):
                    return index("EX-10.3", "msa3.htm", "EX-10.3"), url
                if url.endswith(("msa.htm", "employ.htm")):
                    return body.encode(), url
                if url.endswith("msa3.htm"):
                    return (body + " Different closing words.").encode(), url
                raise AssertionError(f"unexpected request: {url}")

        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            categories = folder / "categories.json"
            categories.write_text(json.dumps({"categories": [{
                "id": "services_outsourcing", "label": "Services", "source": "sec_edgar",
                "queries": ['"master services agreement"'],
                "match_phrases": ["master services agreement", "services agreement"],
                "title_phrases": ["master services agreement", "services agreement"],
                "exhibit_types": ["EX-10"], "target": 2,
            }]}), encoding="utf-8")
            output = folder / "candidates.csv"
            arguments = [
                "--user-agent", "ClauseMap tester@example.invalid", "--categories", str(categories),
                "--output", str(output), "--target", "50", "--pages-per-query", "2", "--delay", "0.2",
                "--cache-dir", str(folder / "cache"),
            ]
            with mock.patch.object(discover_sec_contracts, "SecClient", StubClient), \
                    mock.patch("builtins.print"):
                self.assertEqual(discover_sec_contracts.discover(discover_sec_contracts.parse_args(arguments)), 0)
                rows = discover_sec_contracts.read_candidates(output)
                self.assertEqual([row["company"] for row in rows], ["Alpha Corp", "Delta Corp"])
                self.assertEqual(rows[0]["document_title"], "Master Services Agreement")
                self.assertIn("MASTER SERVICES AGREEMENT", rows[1]["document_title"].upper())
                self.assertFalse(any("000002-index" in url or "000004-index" in url for url in requested))
                self.assertEqual(sum("efts.sec.gov" in url for url in requested), 1)  # category target of 2 stops the search

                requested.clear()
                self.assertEqual(
                    discover_sec_contracts.discover(discover_sec_contracts.parse_args(arguments + ["--resume"])), 0,
                )
                self.assertEqual(requested, [])  # already at target: nothing is requested again
                self.assertEqual(len(discover_sec_contracts.read_candidates(output)), 2)

    def test_a_failed_search_page_ends_that_query_not_the_whole_search(self):
        import socket

        class FlakyClient:
            def __init__(self):
                self.requests = []

            def get(self, url):
                self.requests.append(url)
                if "first" in url:
                    raise socket.timeout("The read operation timed out")
                return json.dumps({"hits": {"hits": [{"_id": "a:b"}]}}).encode(), url

        client = FlakyClient()
        with mock.patch("builtins.print"):
            self.assertEqual(list(discover_sec_contracts.search_hits("first", "2020-01-01", "2020-12-31", client, 3)), [])
        self.assertEqual(len(client.requests), 1)  # no further pages of the failed query
        hits = list(discover_sec_contracts.search_hits("second", "2020-01-01", "2020-12-31", client, 3))
        self.assertEqual(hits, [{"_id": "a:b"}])

    def test_repeated_failures_pause_the_search_and_a_success_resets_it(self):
        import socket
        import urllib.error

        def http(code):
            return urllib.error.HTTPError("https://www.sec.gov/x", code, "error", None, None)

        pauses = []
        backoff = discover_sec_contracts.Backoff(threshold=3, first_pause=60, longest_pause=200, sleeper=pauses.append)
        self.assertIsNone(backoff.failure(http(504)))
        self.assertIsNone(backoff.failure(socket.timeout("timed out")))
        self.assertEqual(backoff.failure(http(502)), 60)        # third failure in a row: pause
        for _ in range(2):
            backoff.failure(http(504))
        self.assertEqual(backoff.failure(http(403)), 120)       # still failing: a longer pause
        for _ in range(3):
            backoff.failure(http(429))
        self.assertEqual(pauses, [60, 120, 200])                # never longer than the cap
        backoff.failure(http(504))
        backoff.success()
        self.assertIsNone(backoff.failure(http(504)))           # the count starts again
        backoff.failure(http(504))
        self.assertEqual(backoff.failure(http(504)), 60)        # and so does the length of the pause
        # A missing page or an oversized exhibit says nothing about the server's health.
        fresh = discover_sec_contracts.Backoff(threshold=1, sleeper=pauses.append)
        self.assertIsNone(fresh.failure(http(404)))
        self.assertIsNone(fresh.failure(ValueError("response exceeds the 10,000,000-byte safety limit")))

    def test_merging_shards_again_keeps_rejections_the_audit_recorded(self):
        def row(url, status="selected_auto_unvalidated", reason=""):
            return {"source_url": url, "selection_status": status, "exclusion_reason": reason}

        previous = [
            row("https://www.sec.gov/Archives/a.htm", "rejected", "amendment to another agreement"),
            row("https://www.sec.gov/Archives/b.htm"),
        ]
        merged = [row("https://www.sec.gov/Archives/a.htm"), row("https://www.sec.gov/Archives/b.htm"),
                  row("https://www.sec.gov/Archives/c.htm")]
        self.assertEqual(carry_rejections(merged, previous), 1)
        self.assertEqual(merged[0]["selection_status"], "rejected")
        self.assertEqual(merged[0]["exclusion_reason"], "amendment to another agreement")
        self.assertEqual([item["selection_status"] for item in merged[1:]], ["selected_auto_unvalidated"] * 2)
        self.assertEqual(carry_rejections(merged, previous), 0)  # nothing left to carry

    def test_an_investor_presentation_that_mentions_an_nda_is_not_an_nda(self):
        category = {"label": "Confidentiality and non-disclosure agreements",
                    "title_phrases": ["non-disclosure agreement", "confidentiality agreement"]}
        deck = ("Exhibit 99.2 Cleansing Materials OCTOBER 2026 SUBJECT TO EXPRESS NON-DISCLOSURE AGREEMENT "
                + "Disclaimer. This presentation has been prepared by the Company. " * 20)
        investor_day = "ZAGG INC INVESTOR DAY CONFIDENTIAL subject to the non-disclosure agreement " + "slide " * 80
        for text in (deck, investor_day):
            self.assertIn("presentation", opening_exclusion_reason(text, category) or "")
        nda = ("Exhibit 10.1 NON-DISCLOSURE AGREEMENT This Non-Disclosure Agreement (this \"Agreement\") is "
               "made between the parties. " + "The Recipient shall keep the information confidential. " * 30)
        self.assertIsNone(opening_exclusion_reason(nda, category))

    def test_a_target_law_is_matched_as_a_whole_word(self):
        india = {"id": "india", "search_phrases": ['"laws of India"'], "accept": ["india"]}
        governed = "This Agreement shall be governed by and construed in accordance with the laws of the State of {}."
        self.assertFalse(discover_sec_contracts.governing_law_matches(governed.format("Indiana"), india))
        self.assertTrue(discover_sec_contracts.governing_law_matches(
            "This Agreement shall be governed by and construed in accordance with the laws of India.", india))
        self.assertFalse(discover_sec_contracts.governing_law_matches("No governing law is stated here.", india))

    def test_governing_law_search_keeps_only_agreements_under_that_law(self):
        def agreement(law_clause, filler):
            return ("DISTRIBUTION AGREEMENT This Distribution Agreement is made between the Supplier and the Distributor. "
                    + f"The Distributor shall promote the products in the territory {filler}. " * 80
                    + law_clause)

        indian = agreement("This Agreement shall be governed by and construed in accordance with the laws of India.", "diligently")
        new_york = agreement(
            "The Distributor is a company incorporated under the laws of India. "
            "This Agreement shall be governed by the laws of the State of New York.", "actively")

        def hit(accession, document, company, file_type):
            return {"_id": f"{accession}:{document}", "_source": {
                "ciks": ["0000000077"], "display_names": [f"{company}  (CIK 0000000077)"],
                "form": "20-F", "file_date": "2024-07-01", "file_type": file_type, "adsh": accession,
            }}

        def index(document, exhibit_type):
            return (f'<table class="tableFile"><tr><td>2</td><td>Distribution Agreement</td>'
                    f'<td><a href="{document}">{document}</a></td><td>{exhibit_type}</td><td>90 KB</td></tr></table>').encode()

        hits = [
            hit("0000000077-24-000001", "in1.htm", "Bharat Pharma Ltd", "EX-4.12"),   # annual-report exhibit 4
            hit("0000000077-24-000002", "ny.htm", "Bharat Pharma Ltd", "EX-10.1"),    # mentions India, New York law
            hit("0000000077-24-000003", "in2.htm", "Bharat Pharma Ltd", "EX-10.2"),   # same company: allowed here
        ]
        searches = []

        class StubClient:
            def __init__(self, *args, **kwargs):
                pass

            def get(self, url):
                if "efts.sec.gov" in url:
                    searches.append(url)
                    first = len(searches) == 1 and "from=0" in url
                    return json.dumps({"hits": {"hits": hits if first else []}}).encode(), url
                if url.endswith("000001-index.html"):
                    return index("in1.htm", "EX-4.12"), url
                if url.endswith("000002-index.html"):
                    return index("ny.htm", "EX-10.1"), url
                if url.endswith("000003-index.html"):
                    return index("in2.htm", "EX-10.2"), url
                if url.endswith("in1.htm"):
                    return indian.encode(), url
                if url.endswith("ny.htm"):
                    return new_york.encode(), url
                if url.endswith("in2.htm"):
                    return (indian + " Courts at Mumbai have jurisdiction.").encode(), url
                raise AssertionError(f"unexpected request: {url}")

        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            categories = folder / "categories.json"
            categories.write_text(json.dumps({
                "categories": [{
                    "id": "sales_distribution_commercialization", "label": "Distribution", "source": "sec_edgar",
                    "queries": ['"distribution agreement"'],
                    "match_phrases": ["distribution agreement"], "title_phrases": ["distribution agreement"],
                    "exhibit_types": ["EX-10"],
                }],
                "governing_law_targets": [{
                    "id": "india", "label": "India", "search_phrases": ['"laws of India"'], "accept": ["india"],
                }],
            }), encoding="utf-8")
            output = folder / "candidates.csv"
            arguments = [
                "--user-agent", "ClauseMap tester@example.invalid", "--categories", str(categories),
                "--output", str(output), "--pages-per-query", "1", "--delay", "0.2",
                "--cache-dir", str(folder / "cache"), "--governing-law", "india", "--law-target", "5",
            ]
            with mock.patch.object(discover_sec_contracts, "SecClient", StubClient), \
                    mock.patch("builtins.print"):
                self.assertEqual(discover_sec_contracts.discover(discover_sec_contracts.parse_args(arguments)), 0)
            rows = discover_sec_contracts.read_candidates(output)
            self.assertEqual([row["sec_exhibit"] for row in rows], ["EX-4.12", "EX-10.2"])
            self.assertTrue(all(row["discovery_query"] == '"distribution agreement" "laws of India"' for row in rows))
            self.assertIn("laws+of+India", searches[0])

            with self.assertRaisesRegex(ValueError, "unknown governing-law target"):
                discover_sec_contracts.discover(discover_sec_contracts.parse_args(arguments + ["--governing-law", "atlantis"]))


if __name__ == "__main__":
    unittest.main()
