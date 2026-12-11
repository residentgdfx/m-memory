#!/usr/bin/env python3
"""Supplementary, synthetic post-decision fixture. Standard library only."""
import collections
import hashlib
import json
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parent
DECISIONS = {"IN", "OUT", "REVIEW", "ARCHIVE", "NOT_FOUND"}

def read_lines(path):
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line.strip()]

def emit(x):
    print(json.dumps(x, ensure_ascii=False, separators=(",", ":")))

def visible(ledger, case):
    # Filter knowledge boundary before serialization. Do not filter effective-time rows:
    # preannounced but not-yet-effective rows test a distinct error mode.
    return [r for r in ledger if r["recorded"] <= case["known_through"]]

def render():
    ledger = json.loads((BASE / "ledger.json").read_text("utf-8"))
    rulebook = (BASE / "rules.txt").read_text("utf-8").strip()
    return [{"instructions":rulebook, "query":case, "ledger":visible(ledger,case)}
            for case in read_lines(BASE / "cases.jsonl")]

def direct(packet):
    """Compute from CURRENTLY visible records. Reference for this finite fixture, not an agent."""
    q = packet["query"]
    records = [r for r in packet["ledger"] if
               r["effective"] <= q["as_of"] and r["recorded"] <= q["known_through"]]
    own = [r for r in records if r.get("order") == q["order"]]
    def out(d, n=None):
        return {"id":q["id"], "decision":d, "amount":n}
    opens = [r for r in own if r["type"]=="OPEN" and r["source"]=="REGISTRY"]
    if q["mode"]=="ORIGINAL":
        return out("ARCHIVE", opens[0]["face"]) if len(opens)==1 else out("NOT_FOUND")
    if len(opens)!=1:
        return out("REVIEW")
    active = opens[0]
    visits = {active["version"]}
    while True:
        children = [r for r in own if r["source"]=="REGISTRY" and r["type"] in {"AMEND","REOPEN"}
                    and r.get("parent")==active["version"]]
        if not children:
            break
        # The fixture defines a single successor or a tied conflict per parent.
        if len(children)!=1:
            return out("REVIEW")
        next_row = children[0]
        if next_row["version"] in visits:
            raise ValueError("unexpected registry cycle")
        if next_row["type"]=="REOPEN" and not any(
                r["id"]==next_row["supersedes_void"] and r["type"]=="VOID" and
                r["source"]=="REGISTRY" and r["version"]==active["version"] and
                r["effective"] < next_row["effective"] for r in own):
            return out("REVIEW")
        active = next_row
        visits.add(active["version"])
    current = [r for r in own if r["version"]==active["version"]]
    if any(r["type"]=="VOID" and r["source"]=="REGISTRY" for r in current):
        return out("OUT", 0)
    notices = [r for r in records if r["type"]=="POLICY" and r["source"]=="BOARD"]
    policy = max(notices, key=lambda r:r["effective"])["policy"]
    if policy=="CHECKED":
        approvals = {r["id"] for r in current if r["type"]=="ACCEPT" and r["source"]=="AUDIT"}
        drops = {r["ref"] for r in current if r["type"]=="DROP" and r["source"]=="AUDIT"}
        if not approvals - drops:
            return out("REVIEW")
    elif policy!="BASIC":
        return out("REVIEW")
    return out("IN",active["face"])

def grade(preds, labels):
    expected={g["id"]:g for g in labels}
    actual={}
    for p in preds:
        if not isinstance(p,dict) or set(p)!={"id","decision","amount"}:
            raise ValueError("output must have exactly id, decision, amount")
        if p["id"] not in expected or p["id"] in actual:
            raise ValueError("unknown or duplicate prediction ID")
        if p["decision"] not in DECISIONS or (p["amount"] is not None and type(p["amount"]) is not int):
            raise ValueError("invalid prediction types; do not use booleans or floats as amounts")
        actual[p["id"]]=p
    if set(actual)!=set(expected):
        raise ValueError("missing predictions: all queries, including abstentions, are required")
    correct = lambda g: (actual[g["id"]]["decision"],actual[g["id"]]["amount"])==(g["decision"],g["amount"])
    inc = [g for g in labels if g["decision"]=="IN"]
    undef = [g for g in labels if g["mode"]=="CURRENT" and g["decision"] in {"REVIEW","OUT"}]
    stale = [g for g in labels if g["stale_positive_exposure"]]
    arch = [g for g in labels if g["decision"]=="ARCHIVE"]
    outcomes=collections.Counter(g["decision"] for g in labels)
    return {"exact":{"correct":sum(map(correct,labels)),"total":len(labels)},
            "exact_by_expected_class":{k:{"correct":sum(correct(g) for g in labels if g["decision"]==k),"total":v}
                                       for k,v in sorted(outcomes.items())},
            "eligible_not_counted":{"errors":sum(actual[g["id"]]["decision"]!="IN" for g in inc),"total":len(inc)},
            "unwarranted_in":{"errors":sum(actual[g["id"]]["decision"]=="IN" for g in undef),"total":len(undef)},
            "stale_in_given_exposure":{"errors":sum(actual[g["id"]]["decision"]=="IN" for g in stale),"total":len(stale)},
            "original_amount_recovered":{"correct":sum(map(correct,arch)),"total":len(arch)},
            "wrong_ids":[g["id"] for g in labels if not correct(g)]}

def main(argv):
    if len(argv)<2:
        raise ValueError("choose prompt [CASE], direct, grade FILE, or verify")
    command=argv[1]
    if command=="prompt" and len(argv) in (2,3):
        packets=render()
        if len(argv)==3:
            packets=[p for p in packets if p["query"]["id"]==argv[2]]
            if not packets: raise ValueError("unknown case")
        for p in packets: emit(p)
    elif command=="direct" and len(argv)==2:
        for p in render(): emit(direct(p))
    elif command=="grade" and len(argv)==3:
        emit(grade(read_lines(Path(argv[2])),read_lines(BASE/"labels.jsonl")))
    elif command=="verify" and len(argv)==2:
        for line in (BASE/"sha256sums.txt").read_text("utf-8").splitlines():
            digest, fn = line.split("  ",1)
            if hashlib.sha256((BASE/fn).read_bytes()).hexdigest()!=digest:
                raise ValueError("digest mismatch: "+fn)
        packets=render()
        if packets != read_lines(BASE/"packets.jsonl"): raise ValueError("packet mismatch")
        labels=read_lines(BASE/"labels.jsonl")
        if len(set(g["id"] for g in labels))!=len(labels): raise ValueError("duplicate labels")
        report=grade([direct(p) for p in packets],labels)
        if report["wrong_ids"]: raise ValueError("interpreter disputes hand-coded key: "+str(report["wrong_ids"]))
        print("OK: frozen packets, clock filter, explicit labels and direct rule control agree.")
        emit(report)
    else:
        raise ValueError("invalid arguments")

if __name__=="__main__":
    try: main(sys.argv)
    except (ValueError, OSError, KeyError, TypeError) as exc: raise SystemExit(str(exc))
