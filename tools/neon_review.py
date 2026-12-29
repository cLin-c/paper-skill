"""Check a dual-model review ledger offline. No file writes, model calls or command execution."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

AXES = ("originality", "importance", "audience", "validity", "clarity")
REVIEWERS = {"codex", "neon"}
DECISIONS = {"FIX", "DISMISS", "EXPERIMENT", "AUTHOR"}


def require(test, message):
    if not test:
        raise ValueError(message)


def field(row, key):
    value = row.get(key)
    require(isinstance(value, str) and value.strip(), f"Missing text: {key}")
    return value.strip()


def records(rows, name):
    require(isinstance(rows, list), f"{name} must be a list")
    result = {}
    for row in rows:
        require(isinstance(row, dict), f"Invalid {name} entry")
        key = field(row, "id")
        require(key not in result, f"Duplicate {name} id: {key}")
        result[key] = row
    return result


def unique_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "Duplicate JSON field")
    return result


def paired(votes):
    """A and B are display positions. The manuscript is first, then second."""
    require(isinstance(votes, list) and len(votes) == 2, "Expected two order-swapped votes")
    require(all(v in ("A", "B", "TIE", "?") for v in votes), "Unknown vote")
    if "?" in votes:
        return "INSUFFICIENT"
    return {("A", "B"): "STRONGER", ("B", "A"): "WEAKER",
            ("TIE", "TIE"): "TIED"}.get(tuple(votes), "UNSTABLE")


def compare_peers(target, peers, version):
    require(isinstance(target, dict), "Missing comparison target")

    def signature(row):
        return tuple(field(row, k).casefold() for k in ("field", "task", "protocol"))

    focus = signature(target)
    seen = set()
    output = {}
    for key, peer in peers.items():
        source = field(peer, "source").casefold()
        match = signature(peer)
        if (peer.get("verified") is not True or not isinstance(peer.get("locator"), str)
                or not peer["locator"].strip()):
            reason = "UNVERIFIED"
        elif match[:2] != focus[:2]:
            reason = "OUT_OF_SCOPE"
        elif match[2] != focus[2]:
            reason = "CONTEXT_ONLY"
        elif peer.get("version") != version:
            reason = "NEEDS_REVIEW"
        elif source in seen:
            reason = "DUPLICATE"
        else:
            seen.add(source)
            output[key] = {"status": "MATCHED", **{
                axis: paired(peer.get(axis, ["?", "?"])) for axis in ("value", "evidence")
            }}
            continue
        output[key] = {"status": reason}
    return output


def assess(data, previous=None):
    require(isinstance(data, dict), "Expected a review object")
    require(type(data.get("synthetic", False)) is bool, "Invalid synthetic flag")
    version = field(data, "version")
    cycle, limit = data.get("cycle"), data.get("limit")
    require(all(type(n) is int and n >= 1 for n in (cycle, limit)), "Invalid cycle or limit")
    require(type(data.get("changed")) is bool, "changed must be boolean")
    scope = field(data, "scope")
    require(scope in ("review", "revise", "experiment"), "Invalid scope")
    reports = data.get("reports")
    require(isinstance(reports, dict) and set(reports) <= REVIEWERS, "Unknown reviewer")
    complete = set()
    for name, report in reports.items():
        require(isinstance(report, dict), "Invalid report")
        if report.get("version") == version and report.get("status") == "COMPLETE":
            for axis in AXES:
                field(report, axis)
            complete.add(name)

    peers = compare_peers(data.get("target"), records(data.get("peers"), "peer"), version)
    matched = [p for p in peers.values() if p["status"] == "MATCHED"]
    if not matched:
        comparison = "INSUFFICIENT"
    elif (any(p["status"] == "NEEDS_REVIEW" for p in peers.values()) or
          any(p[k] in ("INSUFFICIENT", "UNSTABLE") for p in matched for k in ("value", "evidence"))):
        comparison = "PARTIAL"
    else:
        comparison = "COMPARED"
    sources = records(data.get("evidence"), "evidence")
    for src in sources.values():
        field(src, "source")
        field(src, "version")
        require(type(src.get("verified")) is bool, "Evidence needs a boolean verified flag")

    def supported(refs):
        require(isinstance(refs, list), "Evidence references must be a list")
        for ref in refs:
            require(isinstance(ref, str) and ref in sources, f"Unknown evidence: {ref}")
        return bool(refs) and all(sources[r]["verified"] and sources[r]["version"] == version
                                  for r in refs)

    issues = records(data.get("issues"), "issue")
    if previous is not None:
        require(isinstance(previous, dict), "Expected a previous review object")
        prior = records(previous.get("issues"), "previous issue")
        missing = sorted(prior.keys() - issues.keys())
        require(not missing, f"Carry over each previous issue with its disposition: {missing}")
        for qid, old in prior.items():
            if old.get("decision") != issues[qid].get("decision"):
                require(issues[qid].get("previous_decision") == field(old, "decision"),
                        f"Missing or incorrect previous_decision for {qid}")
    runs = records(data.get("runs", []), "run")
    finished = {}
    reported = set()
    for rid, run in runs.items():
        qid = field(run, "issue")
        require(qid in issues, f"Unlinked experiment: {rid}")
        active = issues[qid].get("decision") == "EXPERIMENT"
        require(active or issues[qid].get("previous_decision") == "EXPERIMENT",
                f"Missing experiment history: {rid}")
        status = field(run, "status")
        require(status in ("PLANNED", "PILOT", "FAILED", "REPORTED", "COMPLETE"),
                "Invalid run status")
        if status == "REPORTED":
            field(run, "result")
            if active and field(run, "version") == version:
                reported.add(qid)
        if status == "COMPLETE":
            for k in ("command", "config", "result", "version", "artifact"):
                field(run, k)
            artifact = run["artifact"]
            if active and supported([artifact]) and run["version"] == version:
                finished.setdefault(qid, {})[rid] = artifact

    actions = {}
    for qid, issue in issues.items():
        for k in ("location", "claim", "objection", "response", "rationale"):
            field(issue, k)
        severity = field(issue, "severity")
        require(severity in ("BLOCKING", "MAJOR", "MINOR"), "Invalid severity")
        decision = field(issue, "decision")
        require(decision in DECISIONS, "Invalid decision")
        basis = supported(issue.get("basis"))
        closure = issue.get("closure", {})
        require(isinstance(closure, dict), "Invalid closure")
        checked = closure.get("checked_by", [])
        require(isinstance(checked, list) and all(x in REVIEWERS for x in checked),
                "Invalid re-reviewers")
        refs = closure.get("evidence", [])
        rechecked = (supported(refs) and closure.get("version") == version
                     and set(checked) == complete == REVIEWERS
                     and isinstance(closure.get("change"), str) and closure["change"].strip())
        if decision == "AUTHOR" or (not basis and decision != "EXPERIMENT"):
            action = "AUTHOR_INPUT_NEEDED"
        elif decision == "DISMISS":
            action = "DISMISSED"
        elif decision == "EXPERIMENT":
            field(issue, "test")
            candidates = finished.get(qid, {})
            if not candidates and qid in reported:
                action = "VERIFY_RUN"
            elif not candidates:
                action = "NEEDS_EXPERIMENT"
            elif rechecked and candidates.get(closure.get("run")) in refs:
                action = "CLOSED"
            else:
                action = "RECHECK"
        elif rechecked:
            action = "CLOSED"
        else:
            action = "RECHECK" if closure else "NEEDS_FIX"
        actions[qid] = action

    pending = [q for q, a in actions.items() if a not in ("CLOSED", "DISMISSED")]
    blockers = [q for q in pending if issues[q]["severity"].strip() == "BLOCKING"]
    missing = sorted(REVIEWERS - complete)
    if missing:
        step = "STOP_INCOMPLETE_REVIEW"
    elif not pending and comparison != "COMPARED":
        step = "STOP_LIMITED_COMPARISON"
    elif not pending:
        step = "REVIEW_COMPLETE"
    elif scope == "review":
        step = "STOP_REPORT_ONLY"
    elif cycle >= limit:
        step = "STOP_LIMIT"
    elif cycle > 1 and not data["changed"]:
        step = "STOP_NO_CHANGE"
    elif any(a in ("NEEDS_FIX", "RECHECK") or (a == "NEEDS_EXPERIMENT" and scope == "experiment")
             for a in actions.values()):
        step = "ITERATE"
    else:
        step = "STOP_NEEDS_INPUT"
    return {"version": version, "synthetic": data.get("synthetic", False),
            "missing_reports": missing, "peers": peers,
            "matched": len(matched), "comparison": comparison,
            "actions": actions, "pending": pending, "blockers": blockers, "next": step}


def read_ledger(path):
    return json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--previous", type=Path, help="Check continuity with the previous ledger")
    parser.add_argument("--strict", action="store_true",
                        help="Return 1 for incomplete reports, comparisons or unresolved concerns")
    args = parser.parse_args()
    try:
        previous = read_ledger(args.previous) if args.previous else None
        report = assess(read_ledger(args.ledger), previous)
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(args.strict and report["next"] != "REVIEW_COMPLETE")


if __name__ == "__main__":
    raise SystemExit(main())
