"""Read-only research, preprint, independent-evaluation and standards watch.

The monitor emits metadata-only observations to the GitHub Actions run summary.
It does not create or update a durable local ledger or source baseline.
"""
from __future__ import annotations

import argparse
import email.utils
import hashlib
import html
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
REGISTRY_PATH = HERE / "research_streams.json"
MAX_RESPONSE_BYTES = 2_500_000
MAX_EXCERPT_CHARS = 320
USER_AGENT = "Palang-Research-Observatory/1.0 (+read-only; contact=repository-maintainer)"


class ResearchStreamError(ValueError):
    """Raised when a research source cannot be parsed or validated safely."""


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data and data.strip():
            self.parts.append(data.strip())


def _plain_text(value: str) -> str:
    parser = _TextExtractor()
    try:
        parser.feed(value)
        parser.close()
        text = " ".join(parser.parts)
    except Exception:
        text = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].lower()


def _first_child_text(node: ET.Element, names: set[str]) -> str | None:
    for child in node.iter():
        if child is node:
            continue
        if _local_name(child.tag) in names and child.text:
            value = child.text.strip()
            if value:
                return value
    return None


def _parse_datetime(value: str | None) -> tuple[str | None, str]:
    if not value:
        return None, "DATE_UNKNOWN"
    parsed = None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            parsed = email.utils.parsedate_to_datetime(value)
        except (TypeError, ValueError, OverflowError):
            parsed = None
    if parsed is None:
        return None, "DATE_UNPARSEABLE"
    if parsed.tzinfo is None:
        return None, "DATE_MISSING_TIMEZONE"
    return parsed.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"), "DATE_VERIFIED"


def _validate_https_url(url: str) -> str:
    try:
        parsed = urlparse(url)
        port = parsed.port
    except ValueError as exc:
        raise ResearchStreamError("source URL contains an invalid port") from exc
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or port not in (None, 443)
    ):
        raise ResearchStreamError("source URL must be HTTPS on its public default port")
    return parsed.hostname.lower()


def fetch_url(url: str, *, timeout: float = 12.0,
              max_bytes: int = MAX_RESPONSE_BYTES,
              allowed_redirect_hosts: tuple[str, ...] = ()) -> tuple[bytes, str]:
    """Fetch a public HTTPS URL without credentials; allow only declared host aliases."""
    host = _validate_https_url(url)
    allowed_hosts = {host}
    for alias in allowed_redirect_hosts:
        if not isinstance(alias, str) or not re.fullmatch(r"[A-Za-z0-9.-]+", alias):
            raise ResearchStreamError("invalid allowed redirect host")
        allowed_hosts.add(alias.lower())
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/atom+xml, application/rss+xml, application/xml, application/json, text/html;q=0.8, */*;q=0.1",
            "Accept-Encoding": "identity",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            final_host = _validate_https_url(final_url)
            if final_host not in allowed_hosts:
                raise ResearchStreamError("cross-host redirect rejected")
            body = response.read(max_bytes + 1)
    except urllib.error.HTTPError as exc:
        raise ResearchStreamError(f"HTTP_{exc.code}") from exc
    except urllib.error.URLError as exc:
        raise ResearchStreamError("NETWORK_ERROR") from exc
    if len(body) > max_bytes:
        raise ResearchStreamError("RESPONSE_TOO_LARGE")
    return body, final_url



def _fetch_checked(url: str, fetcher: Callable[..., tuple[bytes, str]],
                   allowed_redirect_hosts: tuple[str, ...] = ()) -> tuple[bytes, str]:
    """Enforce HTTPS and explicit host aliases for production and injected fetchers."""
    expected_host = _validate_https_url(url)
    body, final_url = fetcher(url, allowed_redirect_hosts=allowed_redirect_hosts) if fetcher is fetch_url else fetcher(url)
    final_host = _validate_https_url(final_url)
    allowed_hosts = {expected_host, *(host.lower() for host in allowed_redirect_hosts)}
    if final_host not in allowed_hosts:
        raise ResearchStreamError("CROSS_HOST_REDIRECT_REJECTED")
    if not isinstance(body, bytes):
        raise ResearchStreamError("SOURCE_BODY_MUST_BE_BYTES")
    if len(body) > MAX_RESPONSE_BYTES:
        raise ResearchStreamError("RESPONSE_TOO_LARGE")
    return body, final_url

def _safe_link(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip()
    try:
        parsed = urlparse(value)
    except ValueError:
        return None
    if parsed.scheme not in ("https", "http") or not parsed.hostname or parsed.username or parsed.password:
        return None
    return value[:1000]


def parse_feed(xml_bytes: bytes, *, source_id: str, evidence_class: str,
               now: datetime, lookback_days: int, maximum_items: int,
               relevance: list[str] | None = None) -> list[dict[str, Any]]:
    """Parse RSS 2.0 or Atom safely; do not infer peer-review status from feed syntax."""
    # Scan the entire bounded payload. An attacker can pad an XML prolog so
    # DTD/entity declarations fall beyond a short prefix check.
    upper = xml_bytes.upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ResearchStreamError("DTD_OR_ENTITY_DECLARATION_REJECTED")
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        raise ResearchStreamError("FEED_XML_PARSE_ERROR") from exc
    entries = [
        node for node in root.iter()
        if _local_name(node.tag) in {"item", "entry"}
    ]
    cutoff = now.astimezone(timezone.utc) - timedelta(days=lookback_days)
    output: list[dict[str, Any]] = []
    for node in entries:
        title = _first_child_text(node, {"title"}) or "UNTITLED"
        identifier = _first_child_text(node, {"id", "guid"})
        link = None
        for child in node.iter():
            if _local_name(child.tag) == "link":
                if child.attrib.get("href"):
                    relation = child.attrib.get("rel", "alternate")
                    if relation == "alternate":
                        link = child.attrib["href"]
                        break
                elif child.text and child.text.strip():
                    link = child.text.strip()
                    break
        if not identifier:
            identifier = link
        if not identifier:
            identifier = hashlib.sha256(title.encode("utf-8")).hexdigest()
        date_raw = _first_child_text(node, {"published", "pubdate", "updated", "date", "issued"})
        published_at, date_status = _parse_datetime(date_raw)
        include = True
        if published_at:
            parsed = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
            include = parsed >= cutoff
        if not include:
            continue
        excerpt_raw = _first_child_text(node, {"description", "summary", "content", "encoded"}) or ""
        excerpt = _plain_text(excerpt_raw)[:MAX_EXCERPT_CHARS]
        output.append({
            "source_id": source_id,
            "evidence_class": evidence_class,
            "relevance": list(relevance or []),
            "title": _plain_text(title)[:300] or "UNTITLED",
            "published_at_utc": published_at,
            "date_status": date_status,
            "url": _safe_link(link),
            "source_record_id": str(identifier)[:1000],
            "excerpt": excerpt,
            "peer_review_status": (
                "UNVERIFIED_PREPRINT" if evidence_class == "PREPRINT_UNREVIEWED"
                else "NOT_APPLICABLE_TO_PUBLISHER_NEWS"
            ),
            "human_review_required": True,
        })
    output.sort(key=lambda row: row.get("published_at_utc") or "", reverse=True)
    return output[:maximum_items]


def _crossref_url(source: Mapping[str, Any], now: datetime) -> str:
    lookback = int(source.get("lookback_days", 45))
    since = (now.astimezone(timezone.utc).date() - timedelta(days=lookback)).isoformat()
    params = {
        "query.bibliographic": str(source.get("query", "")),
        "filter": f"type:{source.get('work_type', 'journal-article')},from-pub-date:{since}",
        "rows": str(min(max(int(source.get("maximum_items", 15)), 1), 50)),
        "sort": "published",
        "order": "desc",
    }
    return str(source["base_url"]) + "?" + urllib.parse.urlencode(params)


def parse_crossref(data: Mapping[str, Any], *, source_id: str, evidence_class: str,
                   now: datetime, lookback_days: int, maximum_items: int,
                   relevance: list[str] | None = None) -> list[dict[str, Any]]:
    message = data.get("message")
    if not isinstance(message, Mapping) or not isinstance(message.get("items"), list):
        raise ResearchStreamError("CROSSREF_RESPONSE_SCHEMA_INVALID")
    cutoff = now.astimezone(timezone.utc).date() - timedelta(days=lookback_days)
    output = []
    for item in message["items"][:maximum_items]:
        if not isinstance(item, Mapping):
            continue
        title_value = item.get("title")
        title = title_value[0] if isinstance(title_value, list) and title_value else "UNTITLED"
        date_obj = item.get("published-online") or item.get("published-print") or item.get("published")
        date_parts = date_obj.get("date-parts") if isinstance(date_obj, Mapping) else None
        date_text = None
        if isinstance(date_parts, list) and date_parts and isinstance(date_parts[0], list):
            parts = date_parts[0]
            if len(parts) >= 1:
                date_text = "-".join(str(part).zfill(2) if i > 0 else str(part) for i, part in enumerate(parts[:3]))
        published_at, date_status = _parse_datetime(date_text)
        if date_text and published_at is None:
            try:
                pub_date = date.fromisoformat(date_text[:10])
                published_at = datetime.combine(pub_date, datetime.min.time(), timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
                date_status = "DATE_VERIFIED"
            except ValueError:
                pass
        if published_at:
            if datetime.fromisoformat(published_at.replace("Z", "+00:00")).date() < cutoff:
                continue
        doi = item.get("DOI")
        url = item.get("URL") or (f"https://doi.org/{doi}" if doi else None)
        output.append({
            "source_id": source_id,
            "evidence_class": evidence_class,
            "relevance": list(relevance or []),
            "title": _plain_text(str(title))[:300] or "UNTITLED",
            "published_at_utc": published_at,
            "date_status": date_status,
            "url": _safe_link(str(url)) if url else None,
            "source_record_id": str(doi or item.get("id") or title)[:1000],
            "excerpt": _plain_text(str((item.get("abstract") or "")[:1200]))[:MAX_EXCERPT_CHARS],
            "peer_review_status": "NOT_VERIFIED_BY_CROSSREF_METADATA_ALONE",
            "publisher": _plain_text(str(item.get("publisher") or ""))[:160],
            "journal": _plain_text(str((item.get("container-title") or [""])[0]))[:200] if isinstance(item.get("container-title"), list) else "",
            "human_review_required": True,
        })
    output.sort(key=lambda row: row.get("published_at_utc") or "", reverse=True)
    return output[:maximum_items]


def inspect_source(source: Mapping[str, Any], *, now: datetime,
                   fetcher: Callable[[str], tuple[bytes, str]] = fetch_url) -> dict[str, Any]:
    source_id = str(source.get("id") or "UNKNOWN")
    kind = source.get("kind")
    evidence_class = str(source.get("evidence_class") or "UNCLASSIFIED")
    observed_at = now.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    base = {
        "id": source_id,
        "title": source.get("title"),
        "kind": kind,
        "evidence_class": evidence_class,
        "trust_tier": source.get("trust_tier"),
        "relevance": source.get("relevance", []),
        "observed_at_utc": observed_at,
        "url": source.get("url") or source.get("base_url"),
        "initial_review_candidates": source.get("initial_review_candidates", []),
        "human_review_required": True,
    }
    try:
        if kind in {"rss_or_atom", "html_snapshot"}:
            aliases = tuple(source.get("allowed_redirect_hosts", ()))
            body, final_url = _fetch_checked(str(source["url"]), fetcher, aliases)
            base["final_url"] = final_url
            base["response_bytes"] = len(body)
            base["content_sha256"] = hashlib.sha256(body).hexdigest()
            if kind == "rss_or_atom":
                items = parse_feed(
                    body, source_id=source_id, evidence_class=evidence_class,
                    now=now, lookback_days=int(source.get("lookback_days", 21)),
                    maximum_items=int(source.get("maximum_items", 20)),
                    relevance=source.get("relevance", []),
                )
                base.update({
                    "status": "ITEMS_FOUND" if items else "NO_RECENT_ITEMS",
                    "item_count": len(items),
                    "items": items,
                    "peer_review_policy": source.get("peer_review_status"),
                    "review_rule": source.get("review_rule"),
                })
            else:
                baseline = source.get("baseline_sha256")
                if not baseline:
                    status = "BASELINE_CANDIDATE"
                else:
                    status = "UNCHANGED" if baseline == base["content_sha256"] else "PAGE_CHANGED_REVIEW_REQUIRED"
                base.update({
                    "status": status,
                    "baseline_sha256": baseline,
                    "review_rule": source.get("review_rule"),
                    "baseline_auto_updated": False,
                })
        elif kind == "crossref_works":
            url = _crossref_url(source, now)
            body, final_url = _fetch_checked(url, fetcher)
            base["final_url"] = final_url
            base["response_bytes"] = len(body)
            base["content_sha256"] = hashlib.sha256(body).hexdigest()
            try:
                data = json.loads(body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ResearchStreamError("CROSSREF_JSON_PARSE_ERROR") from exc
            items = parse_crossref(
                data, source_id=source_id, evidence_class=evidence_class,
                now=now, lookback_days=int(source.get("lookback_days", 45)),
                maximum_items=int(source.get("maximum_items", 15)),
                relevance=source.get("relevance", []),
            )
            base.update({
                "status": "ITEMS_FOUND" if items else "NO_RECENT_ITEMS",
                "item_count": len(items),
                "items": items,
                "peer_review_policy": source.get("peer_review_status"),
                "review_rule": source.get("review_rule"),
            })
        else:
            base.update({"status": "UNSUPPORTED_SOURCE_KIND", "error_class": "CONFIGURATION"})
    except Exception as exc:
        # Keep the negative finding, but do not persist exception text or response bodies.
        base.update({
            "status": "FETCH_OR_PARSE_FAILED",
            "error_class": type(exc).__name__,
            "error_code": str(exc)[:100] if isinstance(exc, ResearchStreamError) else "UNSPECIFIED_SOURCE_FAILURE",
            "item_count": 0,
            "items": [],
        })
    return base


def observe(registry: Mapping[str, Any], *,
            now: datetime | None = None,
            fetcher: Callable[[str], tuple[bytes, str]] = fetch_url) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("observer time must be timezone-aware")
    if registry.get("schema") != "palang.research-streams.v1":
        raise ResearchStreamError("unsupported research stream registry schema")
    sources = registry.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ResearchStreamError("research stream registry is empty")
    results = [inspect_source(source, now=current, fetcher=fetcher) for source in sources]
    counts: dict[str, int] = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    items = [item for row in results for item in row.get("items", [])]
    items.sort(key=lambda item: item.get("published_at_utc") or "", reverse=True)
    return {
        "schema": "palang.research-stream-observation.v1",
        "mode": "READ_ONLY_METADATA_SCREENING",
        "observed_at_utc": current.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source_count": len(results),
        "item_count": len(items),
        "review_required_count": sum(1 for item in items if item.get("human_review_required")),
        "failed_source_count": counts.get("FETCH_OR_PARSE_FAILED", 0),
        "source_status_counts": counts,
        "sources": results,
        "items": items,
        "baseline_updates": 0,
        "credentials_used": False,
        "private_data_sent": False,
    }


def as_markdown(report: Mapping[str, Any]) -> str:
    lines = [
        "# Palang AI Research Observatory — source screening",
        "",
        f"- Observation (UTC): {report.get('observed_at_utc')}",
        f"- Mode: {report.get('mode')}",
        f"- Sources checked: {report.get('source_count')}",
        f"- Recent items surfaced: {report.get('item_count')}",
        f"- Sources with fetch/parse failure: {report.get('failed_source_count')}",
        "- Baselines modified: 0",
        "- Credentials or private Palang data sent: no",
        "",
        "## Source status",
        "",
        "| Source | Evidence class | Status | Items |",
        "|---|---|---|---:|",
    ]
    for row in report.get("sources", []):
        lines.append(
            f"| {row.get('id')} | {row.get('evidence_class')} | {row.get('status')} | {row.get('item_count', 0)} |"
        )
        for seed in row.get("initial_review_candidates", []):
            lines.append("")
            lines.append(f"### Seed candidate — {seed.get('title')}")
            lines.append(f"- Source: {row.get('id')} / {seed.get('class', row.get('evidence_class'))}")
            lines.append(f"- Publication date: {seed.get('published_at', 'DATE_UNKNOWN')}")
            if seed.get("consultation_deadline"):
                lines.append(f"- Consultation deadline: {seed['consultation_deadline']}")
            if seed.get("url"):
                lines.append(f"- URL: {seed['url']}")
            if seed.get("initial_summary"):
                lines.append(f"- Finding: {seed['initial_summary']}")
            if seed.get("palang_countertest"):
                lines.append(f"- Palang counter-test: {seed['palang_countertest']}")
            if seed.get("palang_relevance"):
                lines.append(f"- Palang relevance: {seed['palang_relevance']}")
    lines += ["", "## Recent evidence candidates", ""]
    for item in report.get("items", [])[:40]:
        published = item.get("published_at_utc") or item.get("date_status") or "DATE_UNKNOWN"
        url = item.get("url") or ""
        lines.append(
            f"- **[{item.get('evidence_class')}] {item.get('title')}** — {published} — {url}"
        )
        if item.get("peer_review_status"):
            lines.append(f"  - Peer-review classification: {item['peer_review_status']}")
        if item.get("relevance"):
            lines.append(f"  - Palang relevance tags: {', '.join(item['relevance'])}")
        if item.get("excerpt"):
            lines.append(f"  - {item['excerpt'][:MAX_EXCERPT_CHARS]}")
    lines += [
        "",
        "## Interpretation policy",
        "",
        "- Official publisher updates are primary evidence of what the publisher announced, not independent validation of performance claims.",
        "- arXiv records are preprints and remain explicitly unreviewed unless separately verified.",
        "- Crossref journal-article metadata is a discovery candidate; peer review is not proven by Crossref metadata alone.",
        "- METR and AISI reports require per-report review of evaluator independence, vendor participation, methodology and limitations.",
        "- NIST pages can describe drafts or consultations; verify status, version and comment deadlines before treating content as a final standard.",
        "- Negative fetch/parse findings remain visible; missing data is never interpreted as no news.",
        "- This monitor screens metadata only. No claim, result or code change is accepted automatically.",
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", default=str(REGISTRY_PATH))
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args(argv)
    try:
        registry = json.loads(Path(args.registry).read_text(encoding="utf-8"))
        report = observe(registry)
        output = as_markdown(report) if args.format == "markdown" else json.dumps(report, ensure_ascii=False, indent=2)
        print(output)
        return 0 if report["failed_source_count"] == 0 else 2
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({
            "status": "RESEARCH_OBSERVATORY_FAILED",
            "error_class": type(exc).__name__,
            "error_code": str(exc)[:100] if isinstance(exc, ResearchStreamError) else "CONFIGURATION_OR_REGISTRY_ERROR",
        }), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
