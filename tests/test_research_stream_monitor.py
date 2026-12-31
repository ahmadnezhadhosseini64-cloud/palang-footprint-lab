import json
import unittest
from datetime import datetime, timezone
from pathlib import Path

from evaluations.research_observatory.research_stream_monitor import (
    ResearchStreamError,
    as_markdown,
    inspect_source,
    observe,
    parse_crossref,
    parse_feed,
    _SameHostRedirectHandler,
)

NOW = datetime(2026, 12, 31, 12, 0, tzinfo=timezone.utc)

RSS = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
<item><title>Recent model evaluation note</title><link>https://openai.com/news/recent</link>
<guid>https://openai.com/news/recent</guid><pubDate>Wed, 30 Dec 2026 10:00:00 GMT</pubDate>
<description>Research and evaluation update.</description></item>
<item><title>Old note</title><link>https://openai.com/news/old</link>
<pubDate>Wed, 01 Jan 2025 10:00:00 GMT</pubDate></item>
<item><title>Undated notice</title><link>https://openai.com/news/undated</link></item>
</channel></rss>"""

ATOM = b"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
<entry><id>https://arxiv.org/abs/2612.00001</id>
<title>Agent observability under adversarial pressure</title>
<link rel="alternate" href="https://arxiv.org/abs/2612.00001"/>
<published>2026-12-30T07:00:00Z</published><summary>Preprint abstract.</summary></entry>
</feed>"""


class ResearchStreamMonitorTests(unittest.TestCase):
    def test_rss_recent_items_keep_date_unknown_and_filter_old_items(self):
        items = parse_feed(
            RSS, source_id="openai-news", evidence_class="OFFICIAL_PUBLISHER",
            now=NOW, lookback_days=21, maximum_items=20,
        )
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["title"], "Recent model evaluation note")
        self.assertEqual(items[0]["date_status"], "DATE_VERIFIED")
        self.assertEqual(items[1]["title"], "Undated notice")
        self.assertEqual(items[1]["date_status"], "DATE_UNKNOWN")
        self.assertEqual(items[0]["peer_review_status"], "NOT_APPLICABLE_TO_PUBLISHER_NEWS")

    def test_atom_arxiv_items_are_explicitly_unreviewed_preprints(self):
        items = parse_feed(
            ATOM, source_id="arxiv-ai", evidence_class="PREPRINT_UNREVIEWED",
            now=NOW, lookback_days=21, maximum_items=20,
        )
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["url"], "https://arxiv.org/abs/2612.00001")
        self.assertEqual(items[0]["peer_review_status"], "UNVERIFIED_PREPRINT")

    def test_dtd_and_entity_declarations_are_rejected_even_after_padded_prolog(self):
        hostile = b" " * 5000 + b'<!DOCTYPE feed [<!ENTITY x "boom">]><rss><channel><item><title>&x;</title></item></channel></rss>'
        with self.assertRaisesRegex(ResearchStreamError, "DTD_OR_ENTITY"):
            parse_feed(hostile, source_id="x", evidence_class="PREPRINT_UNREVIEWED",
                       now=NOW, lookback_days=21, maximum_items=10)

    def test_malformed_port_in_public_source_url_is_rejected(self):
        from evaluations.research_observatory.research_stream_monitor import _validate_https_url
        with self.assertRaisesRegex(ResearchStreamError, "invalid port"):
            _validate_https_url("https://example.org:not-a-port/feed.xml")

    def test_crossref_journal_article_metadata_does_not_claim_peer_review(self):
        payload = {
            "message": {
                "items": [{
                    "type": "journal-article",
                    "DOI": "10.1000/example",
                    "title": ["Robust evaluation of AI agents"],
                    "URL": "https://doi.org/10.1000/example",
                    "publisher": "Example Society",
                    "container-title": ["Journal of AI Evaluation"],
                    "published-online": {"date-parts": [[2026, 12, 30]]},
                }]
            }
        }
        items = parse_crossref(
            payload, source_id="crossref", evidence_class="JOURNAL_ARTICLE_METADATA_CANDIDATE",
            now=NOW, lookback_days=45, maximum_items=10,
        )
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["peer_review_status"], "NOT_VERIFIED_BY_CROSSREF_METADATA_ALONE")
        self.assertEqual(items[0]["journal"], "Journal of AI Evaluation")

    def test_page_first_observation_is_candidate_not_unchanged(self):
        source = {
            "id": "nist",
            "kind": "html_snapshot",
            "url": "https://www.nist.gov/framework",
            "evidence_class": "STANDARD_OR_FRAMEWORK",
            "baseline_sha256": None,
        }
        fetcher = lambda url: (b"<html>draft framework v2</html>", url)
        result = inspect_source(source, now=NOW, fetcher=fetcher)
        self.assertEqual(result["status"], "BASELINE_CANDIDATE")
        self.assertFalse(result["baseline_auto_updated"])
        self.assertEqual(len(result["content_sha256"]), 64)

    def test_page_change_requires_review_and_never_updates_baseline(self):
        body = b"<html>new draft</html>"
        import hashlib
        source = {
            "id": "nist", "kind": "html_snapshot",
            "url": "https://www.nist.gov/framework",
            "evidence_class": "STANDARD_OR_FRAMEWORK",
            "baseline_sha256": hashlib.sha256(b"<html>old draft</html>").hexdigest(),
        }
        result = inspect_source(source, now=NOW, fetcher=lambda url: (body, url))
        self.assertEqual(result["status"], "PAGE_CHANGED_REVIEW_REQUIRED")
        self.assertEqual(result["baseline_sha256"], source["baseline_sha256"])
        self.assertFalse(result["baseline_auto_updated"])

    def test_cross_host_redirect_is_rejected(self):
        source = {
            "id": "example", "kind": "html_snapshot",
            "url": "https://www.nist.gov/framework",
            "evidence_class": "STANDARD_OR_FRAMEWORK",
            "baseline_sha256": None,
        }
        fetcher = lambda url: (b"<html>content</html>", "https://evil.example/collect")
        result = inspect_source(source, now=NOW, fetcher=fetcher)
        self.assertEqual(result["status"], "FETCH_OR_PARSE_FAILED")
        self.assertEqual(result["error_code"], "CROSS_HOST_REDIRECT_REJECTED")

    def test_real_redirect_handler_blocks_cross_host_before_following(self):
        from urllib.request import Request

        handler = _SameHostRedirectHandler()
        request = Request("https://www.nist.gov/ai-rmf")
        with self.assertRaisesRegex(ResearchStreamError, "CROSS_HOST_REDIRECT_REJECTED"):
            handler.redirect_request(
                request, None, 302, "Found", {},
                "https://evil.example/collect",
            )
        with self.assertRaisesRegex(ResearchStreamError, "public default port"):
            handler.redirect_request(
                request, None, 302, "Found", {},
                "https://www.nist.gov:8443/other",
            )
        same_host = handler.redirect_request(
            request, None, 302, "Found", {}, "/ai-rmf/latest"
        )
        self.assertEqual(same_host.full_url, "https://www.nist.gov/ai-rmf/latest")

    def test_negative_fetch_findings_are_preserved_in_report(self):
        registry = {
            "schema": "palang.research-streams.v1",
            "sources": [
                {
                    "id": "openai-news", "kind": "rss_or_atom",
                    "url": "https://openai.com/news/rss.xml",
                    "evidence_class": "OFFICIAL_PUBLISHER",
                    "lookback_days": 21, "maximum_items": 10,
                },
                {
                    "id": "aisi", "kind": "html_snapshot",
                    "url": "https://www.aisi.gov.uk/research",
                    "evidence_class": "GOVERNMENT_EVALUATION_RESEARCH",
                    "baseline_sha256": None,
                },
            ],
        }
        def failing_fetcher(url):
            if "openai.com" in url:
                raise OSError("network unavailable")
            return b"<html>research page</html>", url
        report = observe(registry, now=NOW, fetcher=failing_fetcher)
        self.assertEqual(report["failed_source_count"], 1)
        statuses = {row["id"]: row["status"] for row in report["sources"]}
        self.assertEqual(statuses["openai-news"], "FETCH_OR_PARSE_FAILED")
        self.assertEqual(statuses["aisi"], "BASELINE_CANDIDATE")
        self.assertIn("FETCH_OR_PARSE_FAILED", as_markdown(report))

    def test_registry_includes_new_independent_research_and_standards_streams(self):
        registry_path = Path(__file__).parents[1] / "evaluations" / "research_observatory" / "research_streams.json"
        registry = json.loads(registry_path.read_text(encoding="utf-8"))
        sources = {item["id"]: item for item in registry["sources"]}
        self.assertEqual(registry["schema"], "palang.research-streams.v1")
        expected = {
            "aisi-blog-updates": "GOVERNMENT_EVALUATION_RESEARCH",
            "metr-updates": "INDEPENDENT_EVALUATION",
            "nist-si-rmf-2-draft": "STANDARD_OR_FRAMEWORK",
        }
        for source_id, evidence_class in expected.items():
            self.assertEqual(sources[source_id]["kind"], "html_snapshot")
            self.assertEqual(sources[source_id]["evidence_class"], evidence_class)
            self.assertIsNone(sources[source_id]["baseline_sha256"])
            self.assertTrue(sources[source_id]["review_rule"])
        self.assertIn("draft", sources["nist-si-rmf-2-draft"]["review_rule"].lower())
        self.assertIn("partner", sources["metr-updates"]["review_rule"].lower())

    def test_invalid_registry_is_rejected(self):
        with self.assertRaisesRegex(ResearchStreamError, "schema"):
            observe({"schema": "wrong", "sources": []}, now=NOW)


if __name__ == "__main__":
    unittest.main(verbosity=2)
