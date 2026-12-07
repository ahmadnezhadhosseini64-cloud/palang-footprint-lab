"""Live GitHub-backed CL ledger for independent A/B/C point handoffs.

Transport is append-only GitHub PR conversation comments in private RAHM PR #3.
No branch merge/promotion or GOLDEN write is performed by this module.
"""
from __future__ import annotations
import json
import base64
import hashlib
import os
import re
import urllib.error
import urllib.parse
import urllib.request

REPOSITORY = "palang-public-lab-synthetic/fixture-ledger"
LEDGER_PR = 3
MARKER = "PALANG-CL-TRANSFER-V1"
API = "https://api.github.com"
ROUTE_EDGES = {
    "FORWARD": {"A": "B", "B": "C", "C": "A"},
    "REVERSE": {"A": "C", "C": "B", "B": "A"},
    "DIRECT_AC": {"A": "C", "C": "A"},
}

class CLLedgerError(RuntimeError):
    pass

def _request(method, path, token, body=None):
    if not token or not isinstance(token, str):
        raise CLLedgerError("GitHub token is required; no unauthenticated fallback")
    url = path if path.startswith("https://") else API + path
    data = None if body is None else json.dumps(body, separators=(",", ":")).encode()
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": "Bearer " + token,
        "X-GitHub-Api-Version": "2022-11-28",
        "Content-Type": "application/json",
        "User-Agent": "Palang-CL-Ledger/1.0",
    })
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw) if raw else None, response.headers.get("Link", "")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        if exc.code == 422:
            raise CLLedgerError("GitHub rejected duplicate/invalid ledger write: " + detail) from exc
        raise CLLedgerError(f"GitHub API {exc.code}: {detail}") from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise CLLedgerError("GitHub ledger unavailable; preserve task as OPEN") from exc

def _comment_body(envelope):
    return MARKER + "\n" + json.dumps(envelope, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def _parse_comment(comment):
    body = comment.get("body", "")
    prefix = MARKER + "\n"
    if not isinstance(body, str) or not body.startswith(prefix):
        return None
    try:
        value = json.loads(body[len(prefix):])
    except (TypeError, ValueError) as exc:
        raise CLLedgerError(f"Malformed CL comment {comment.get('id')}") from exc
    if not isinstance(value, dict):
        raise CLLedgerError(f"Non-object CL comment {comment.get('id')}")
    value["_ledger_comment_id"] = comment.get("id")
    value["_ledger_comment_url"] = comment.get("html_url")
    return value

def read_ledger(token, *, repository=REPOSITORY, pr_number=LEDGER_PR):
    """Read every page of the private PR conversation and return valid CL envelopes."""
    path = f"/repos/{repository}/issues/{int(pr_number)}/comments?per_page=100"
    comments = []
    while path:
        page, link = _request("GET", path, token)
        if not isinstance(page, list):
            raise CLLedgerError("GitHub returned an invalid comment page")
        comments.extend(page)
        match = re.search(r'<([^>]+)>;\s*rel="next"', link or "")
        path = match.group(1) if match else None
    parsed = []
    for comment in comments:
        item = _parse_comment(comment)
        if item is not None:
            parsed.append(item)
    return parsed

def publish_transfer(envelope, *, token=None, repository=REPOSITORY, pr_number=LEDGER_PR):
    """Append one immutable transfer envelope to the private Copy2 PR ledger."""
    token = token or os.environ.get("GITHUB_TOKEN")
    # Import lazily so this module can be tested independently.
    from cl_transfer import validate_transfer_envelope
    validate_transfer_envelope(
        envelope,
        expected_parent_receipt_id=envelope.get("previous_receipt_id"),
    )
    verify_source_and_manifest(envelope, token=token, repository=repository)
    existing = read_ledger(token, repository=repository, pr_number=pr_number)
    transfer_id = envelope["transfer_id"]
    if any(item.get("transfer_id") == transfer_id for item in existing):
        raise CLLedgerError("transfer replay detected in durable ledger")
    if any(item.get("current_receipt_id") == envelope["current_receipt_id"] for item in existing):
        raise CLLedgerError("receipt replay detected in durable ledger")
    body = {"body": _comment_body(envelope)}
    result, _ = _request(
        "POST", f"/repos/{repository}/issues/{int(pr_number)}/comments",
        token, body,
    )
    # A successful POST is not a durable receipt. Independently fetch the
    # ledger again and require exactly one byte-equivalent canonical envelope.
    readback = read_ledger(token, repository=repository, pr_number=pr_number)
    matches = [
        item for item in readback
        if item.get("transfer_id") == transfer_id
        and item.get("current_receipt_id") == envelope["current_receipt_id"]
    ]
    if len(matches) != 1:
        raise CLLedgerError(
            f"post-write readback expected exactly one matching envelope; found {len(matches)}"
        )
    observed = dict(matches[0])
    observed.pop("_ledger_comment_id", None)
    observed.pop("_ledger_comment_url", None)
    canonical = lambda value: json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    if canonical(observed) != canonical(envelope):
        raise CLLedgerError("post-write readback differs from the published canonical envelope")
    if result.get("id") is not None and matches[0].get("_ledger_comment_id") != result.get("id"):
        raise CLLedgerError("post-write readback comment ID differs from POST response")
    return {
        "published": True,
        "ledger_comment_id": matches[0].get("_ledger_comment_id"),
        "ledger_comment_url": matches[0].get("_ledger_comment_url"),
        "transfer_id": transfer_id,
        "receipt_id": envelope["current_receipt_id"],
        "readback_verified": True,
    }

def verify_source_and_manifest(envelope, *, token=None, repository=REPOSITORY):
    """Verify the exact source commit and every manifested file at that commit."""
    token = token or os.environ.get("GITHUB_TOKEN")
    source_sha = envelope.get("source_sha")
    commit, _ = _request("GET", f"/repos/{repository}/commits/{source_sha}", token)
    if not isinstance(commit, dict) or commit.get("sha") != source_sha:
        raise CLLedgerError("source commit readback does not match the envelope SHA")
    for item in envelope.get("artifact_manifest", []):
        path = item["path"]
        encoded_path = urllib.parse.quote(path, safe="/")
        query = urllib.parse.urlencode({"ref": source_sha})
        result, _ = _request("GET", f"/repos/{repository}/contents/{encoded_path}?{query}", token)
        if not isinstance(result, dict) or result.get("encoding") != "base64":
            raise CLLedgerError(f"artifact could not be read at source SHA: {path}")
        try:
            raw = base64.b64decode(result.get("content", ""), validate=False)
        except (ValueError, TypeError) as exc:
            raise CLLedgerError(f"artifact content is not valid base64: {path}") from exc
        if hashlib.sha256(raw).hexdigest() != item["sha256"]:
            raise CLLedgerError(f"artifact SHA-256 mismatch at source SHA: {path}")
    return True

def accept_transfer_from_ledger(*, receiving_point, expected_parent_receipt_id,
                                token=None, repository=REPOSITORY, pr_number=LEDGER_PR):
    """Independently read and validate exactly one transfer addressed to this point."""
    token = token or os.environ.get("GITHUB_TOKEN")
    from cl_transfer import accept_transfer
    entries = read_ledger(token, repository=repository, pr_number=pr_number)
    candidates = [
        item for item in entries
        if item.get("to_point") == receiving_point
        and item.get("previous_receipt_id") == expected_parent_receipt_id
    ]
    if len(candidates) != 1:
        raise CLLedgerError(
            f"expected exactly one parent-linked transfer for {receiving_point}; found {len(candidates)}"
        )
    envelope = dict(candidates[0])
    envelope.pop("_ledger_comment_id", None)
    envelope.pop("_ledger_comment_url", None)
    seen = {item.get("transfer_id") for item in entries if item.get("transfer_id")}
    # The selected envelope is already in the ledger; replay detection here checks
    # duplicate IDs across the full ledger, then validates this one occurrence.
    if sum(1 for item in entries if item.get("transfer_id") == envelope.get("transfer_id")) != 1:
        raise CLLedgerError("duplicate transfer ID in durable ledger")
    accepted = accept_transfer(
        envelope,
        receiving_point=receiving_point,
        expected_parent_receipt_id=expected_parent_receipt_id,
    )
    accepted["ledger_comment_id"] = candidates[0].get("_ledger_comment_id")
    accepted["ledger_comment_url"] = candidates[0].get("_ledger_comment_url")
    return accepted


ACK_MARKER = "PALANG-CL-ACK-V1"
ACK_REQUIRED_FIELDS = {
    "schema_version", "project_root", "mission_id", "ack_id", "transfer_id",
    "receipt_id", "parent_receipt_id", "sender_point", "receiver_point",
    "source_sha", "payload_sha256", "status", "received_at_utc",
    "received_at_tehran",
}


def _canonical_ack(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _validate_ack(ack):
    if not isinstance(ack, dict) or set(ack) != ACK_REQUIRED_FIELDS:
        raise CLLedgerError("CL ACK missing or contains unknown fields")
    if ack.get("schema_version") != 1 or ack.get("project_root") != "POINT-0/GOLDEN":
        raise CLLedgerError("CL ACK is not connected to POINT-0/GOLDEN")
    if ack.get("mission_id") != "PALANG-SHARED-MISSION" or ack.get("status") != "ACCEPTED":
        raise CLLedgerError("CL ACK mission or acceptance status invalid")
    for key in ("ack_id", "transfer_id", "receipt_id", "parent_receipt_id"):
        if not isinstance(ack.get(key), str) or not ack[key].strip():
            raise CLLedgerError(f"CL ACK {key} required")
    if ack.get("sender_point") not in {"A", "B", "C"}:
        raise CLLedgerError("CL ACK sender point invalid")
    if ack.get("receiver_point") not in {"A", "B", "C"} or ack["receiver_point"] == ack["sender_point"]:
        raise CLLedgerError("CL ACK receiver point invalid")
    if not isinstance(ack.get("source_sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", ack["source_sha"]):
        raise CLLedgerError("CL ACK source SHA invalid")
    if not isinstance(ack.get("payload_sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", ack["payload_sha256"]):
        raise CLLedgerError("CL ACK payload digest invalid")
    from datetime import datetime
    from zoneinfo import ZoneInfo
    try:
        utc = datetime.fromisoformat(ack["received_at_utc"].replace("Z", "+00:00"))
        tehran = datetime.fromisoformat(ack["received_at_tehran"])
    except (TypeError, ValueError) as exc:
        raise CLLedgerError("CL ACK timestamp invalid") from exc
    if (utc.tzinfo is None or not ack["received_at_utc"].endswith("Z")
            or utc.utcoffset().total_seconds() != 0):
        raise CLLedgerError("CL ACK UTC timestamp must use Z")
    zone = ZoneInfo("Asia/Tehran")
    if tehran.tzinfo is None or tehran.utcoffset() != zone.utcoffset(tehran):
        raise CLLedgerError("CL ACK Tehran timestamp must use Asia/Tehran")
    if utc != tehran:
        raise CLLedgerError("CL ACK UTC and Tehran timestamps are different instants")
    return True


def _parse_ack_comment(comment):
    body = comment.get("body", "")
    prefix = ACK_MARKER + "\n"
    if not isinstance(body, str) or not body.startswith(prefix):
        return None
    try:
        value = json.loads(body[len(prefix):])
    except (TypeError, ValueError) as exc:
        raise CLLedgerError(f"Malformed CL ACK comment {comment.get('id')}") from exc
    _validate_ack(value)
    value["_ledger_comment_id"] = comment.get("id")
    value["_ledger_comment_url"] = comment.get("html_url")
    return value


def read_ack_ledger(token, *, repository=REPOSITORY, pr_number=LEDGER_PR):
    """Read every page of immutable receiver ACKs from the private RAHM ledger."""
    if repository != REPOSITORY or pr_number != LEDGER_PR:
        raise CLLedgerError("CL ACK destination is fixed to the private RAHM ledger")
    path = f"/repos/{repository}/issues/{int(pr_number)}/comments?per_page=100"
    comments = []
    while path:
        page, link = _request("GET", path, token)
        if not isinstance(page, list):
            raise CLLedgerError("GitHub returned an invalid CL ACK comment page")
        comments.extend(page)
        match = re.search(r'<([^>]+)>;\s*rel="next"', link or "")
        path = match.group(1) if match else None
    return [item for comment in comments if (item := _parse_ack_comment(comment)) is not None]


def publish_ack(ack, *, token=None, repository=REPOSITORY, pr_number=LEDGER_PR):
    """Append an immutable ACK; exact retries return the original durable receipt."""
    token = token or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise CLLedgerError("GitHub token is required for CL ACK")
    if repository != REPOSITORY or pr_number != LEDGER_PR:
        raise CLLedgerError("CL ACK destination is fixed to the private RAHM ledger")
    _validate_ack(ack)
    existing = read_ack_ledger(token, repository=repository, pr_number=pr_number)
    same_transfer = [
        item for item in existing
        if item.get("transfer_id") == ack["transfer_id"]
        and item.get("receiver_point") == ack["receiver_point"]
    ]
    same_id = [item for item in existing if item.get("ack_id") == ack["ack_id"]]
    if len(same_transfer) > 1 or len(same_id) > 1:
        raise CLLedgerError("duplicate CL ACK identity already exists")
    if same_transfer:
        observed = dict(same_transfer[0])
        observed.pop("_ledger_comment_id", None)
        observed.pop("_ledger_comment_url", None)
        if _canonical_ack(observed) != _canonical_ack(ack):
            raise CLLedgerError("immutable CL ACK identity conflict")
        return {
            "published": False,
            "idempotent_replay": True,
            "ledger_comment_id": same_transfer[0].get("_ledger_comment_id"),
            "ledger_comment_url": same_transfer[0].get("_ledger_comment_url"),
            "ack_id": ack["ack_id"],
            "transfer_id": ack["transfer_id"],
        }
    if same_id:
        raise CLLedgerError("CL ACK id is already bound to a different transfer")

    result, _ = _request(
        "POST",
        f"/repos/{repository}/issues/{int(pr_number)}/comments",
        token,
        {"body": ACK_MARKER + "\n" + _canonical_ack(ack)},
    )
    if not isinstance(result, dict):
        raise CLLedgerError("CL ACK append returned an invalid response")
    readback = read_ack_ledger(token, repository=repository, pr_number=pr_number)
    matches = [
        item for item in readback
        if item.get("transfer_id") == ack["transfer_id"]
        and item.get("receiver_point") == ack["receiver_point"]
    ]
    if len(matches) != 1:
        raise CLLedgerError(f"CL ACK read-back expected exactly one record; found {len(matches)}")
    observed = dict(matches[0])
    comment_id = observed.pop("_ledger_comment_id", None)
    comment_url = observed.pop("_ledger_comment_url", None)
    if _canonical_ack(observed) != _canonical_ack(ack):
        raise CLLedgerError("CL ACK exact read-back content mismatch")
    if result.get("id") is not None and comment_id != result.get("id"):
        raise CLLedgerError("CL ACK read-back comment ID differs from POST response")
    if not isinstance(comment_id, int) or not isinstance(comment_url, str) or not comment_url:
        raise CLLedgerError("CL ACK read-back lacks durable comment identity")
    return {
        "published": True,
        "idempotent_replay": False,
        "ledger_comment_id": comment_id,
        "ledger_comment_url": comment_url,
        "ack_id": ack["ack_id"],
        "transfer_id": ack["transfer_id"],
    }


def reconcile_transfer_ack(transfer_id, receiver_point, *, token=None,
                           repository=REPOSITORY, pr_number=LEDGER_PR):
    """Reconcile one durable transfer with exactly one matching durable receiver ACK."""
    token = token or os.environ.get("GITHUB_TOKEN")
    if not token:
        raise CLLedgerError("GitHub token is required for CL reconciliation")
    if repository != REPOSITORY or pr_number != LEDGER_PR:
        raise CLLedgerError("CL reconciliation destination is fixed to the private RAHM ledger")
    transfers = [item for item in read_ledger(token, repository=repository, pr_number=pr_number)
                 if item.get("transfer_id") == transfer_id]
    if len(transfers) != 1:
        raise CLLedgerError(f"CL reconciliation expected one transfer; found {len(transfers)}")
    envelope = dict(transfers[0])
    transfer_comment_id = envelope.pop("_ledger_comment_id", None)
    transfer_comment_url = envelope.pop("_ledger_comment_url", None)
    from cl_transfer import validate_transfer_envelope
    validate_transfer_envelope(
        envelope,
        expected_parent_receipt_id=envelope.get("previous_receipt_id"),
    )
    if envelope.get("to_point") != receiver_point:
        raise CLLedgerError("CL reconciliation receiver does not match transfer target")
    acks = [
        item for item in read_ack_ledger(token, repository=repository, pr_number=pr_number)
        if item.get("transfer_id") == transfer_id and item.get("receiver_point") == receiver_point
    ]
    if len(acks) != 1:
        raise CLLedgerError(f"CL reconciliation expected one receiver ACK; found {len(acks)}")
    ack = dict(acks[0])
    ack_comment_id = ack.pop("_ledger_comment_id", None)
    ack_comment_url = ack.pop("_ledger_comment_url", None)
    expected = {
        "transfer_id": envelope["transfer_id"],
        "receipt_id": envelope["current_receipt_id"],
        "parent_receipt_id": envelope["previous_receipt_id"],
        "sender_point": envelope["from_point"],
        "receiver_point": envelope["to_point"],
        "source_sha": envelope["source_sha"],
        "payload_sha256": envelope["payload_sha256"],
        "status": "ACCEPTED",
    }
    for key, value in expected.items():
        if ack.get(key) != value:
            raise CLLedgerError(f"CL reconciliation ACK mismatch: {key}")
    return {
        "status": "RECONCILED",
        "transfer_id": transfer_id,
        "ack_id": ack["ack_id"],
        "transfer_comment_id": transfer_comment_id,
        "transfer_comment_url": transfer_comment_url,
        "ack_comment_id": ack_comment_id,
        "ack_comment_url": ack_comment_url,
    }

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Publish or receive Palang CL ledger envelopes.")
    parser.add_argument("operation", choices=("read",))
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN missing; no operation performed")
    print(json.dumps(read_ledger(token), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
