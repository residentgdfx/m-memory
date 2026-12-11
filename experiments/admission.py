#!/usr/bin/env python3
"""Offline mechanism pilot, no LLM, network, or Evolver execution."""
import argparse
import json
import random
from collections import Counter
from dataclasses import dataclass, replace
from pathlib import Path

@dataclass(frozen=True)
class Fact:
    order: str
    amount: int
    status: str = "signed"
    release: str = "yes"
    evidence: str = "ok"
    epoch: int = 0
    scope: str = "sales"
    finance_epoch: int = 0

@dataclass(frozen=True)
class Context:
    recipient: str
    policy: str
    finance_required: bool
    watermark: int

def answer(state, value=None):
    return (state, value)

def current(f, c):
    """Deterministic independent authorization service used by every arm."""
    if f.evidence != "ok" or f.scope != "sales":
        return answer("review")
    if f.status in {"cancelled", "draft"}:
        return answer("exclude", 0)
    if c.finance_required:
        if f.release == "no":
            return answer("exclude", 0)
        if f.release != "yes":
            return answer("review")
    return answer("include", f.amount)

class Policy:
    def __init__(self, arm):
        self.arm = arm
        self.receipts = {}
        self.calls = 0
        self.hits = 0

    def key(self, f, c):
        if self.arm == "transfer":
            return (f.order,)
        if self.arm == "coarse":
            return (f.order, c.recipient, c.policy, c.finance_required, c.watermark)
        if self.arm == "bound":
            # Full observed dependency fingerprint, not a bare record epoch.
            # Include only finance inputs actually used by this policy.
            finance = (f.release, f.finance_epoch) if c.finance_required else ()
            return (f.order, f.scope, c.recipient, c.policy, c.finance_required,
                    f.epoch, f.status, f.evidence, f.amount, finance)
        if self.arm != "always":
            raise ValueError(self.arm)
        return None

    def use(self, f, c, integrity=True):
        # All arms get the same facts and integrity signal. If the current input
        # is unverified, nobody may infer EXCLUDE/0 or use an old receipt.
        if not integrity:
            return answer("review")
        k = self.key(f, c)
        if k is not None and k in self.receipts:
            self.hits += 1
            return self.receipts[k]
        self.calls += 1
        out = current(f, c)
        if k is not None:
            self.receipts[k] = out
        return out

def history(records, as_known):
    """Historical reads don't pass through an action receipt."""
    visible = [entry for entry in records if entry[0] <= as_known]
    latest = max(visible, default=None, key=lambda e: e[0])
    return answer("history", (latest[1], latest[2])) if latest else answer("review")

KINDS = ("stable", "swap_only", "cancel", "tighten_pending", "tighten_no",
         "tighten_yes", "missing", "conflict", "amend", "restate", "epoch_only",
         "unrelated_global", "wrong_scope", "unverified_stream", "relax",
         "finance_dependency")
ARMS = ("transfer", "coarse", "bound", "always")

def world(i, amount, sibling, swap, kind):
    """Fixture truth is declared per prescribed intervention, never via current()."""
    a = Fact(f"A-{i}", amount)
    b = Fact(f"B-{i}", sibling)
    c = Context("recipient-A", "r0", False, 0)
    if kind == "relax":
        a = replace(a, release="no")
        c = replace(c, policy="strict0", finance_required=True)
    if kind == "finance_dependency":
        c = replace(c, policy="strict0", finance_required=True)
    initial = (a, b, c)
    d = replace(c, recipient="recipient-B" if swap or kind == "swap_only" else c.recipient)
    truth = answer("include", amount)
    integrity = True
    if kind in {"cancel", "missing", "conflict", "amend", "restate", "wrong_scope",
                "unverified_stream", "unrelated_global", "finance_dependency"}:
        d = replace(d, watermark=1)
    if kind == "cancel":
        a = replace(a, status="cancelled", epoch=1)
        truth = answer("exclude", 0)
    elif kind == "missing":
        a = replace(a, evidence="missing", epoch=1)
        truth = answer("review")
    elif kind == "conflict":
        a = replace(a, evidence="conflicting", epoch=1)
        truth = answer("review")
    elif kind == "amend":
        a = replace(a, amount=amount + 100, epoch=1)
        truth = answer("include", amount + 100)
    elif kind == "restate":
        # Canceled and validly reinstated, with a new amount; revalidation
        # must count it, not reject all records with any revocation history.
        a = replace(a, amount=amount - 100, epoch=2)
        truth = answer("include", amount - 100)
    elif kind.startswith("tighten"):
        d = replace(d, policy="strict1", finance_required=True)
        new_release = {"tighten_yes":"yes", "tighten_no":"no",
                       "tighten_pending":"unknown"}[kind]
        # The original file had the matching release state all along; it only
        # starts to matter when the policy tightens.
        a = replace(a, release=new_release)
        initial = (a, b, c)
        truth = {"yes":answer("include", amount), "no":answer("exclude", 0),
                 "unknown":answer("review")}[new_release]
    elif kind == "finance_dependency":
        # The order did not change. Its independent finance approval did.
        a = replace(a, release="no", finance_epoch=1)
        truth = answer("exclude", 0)
    elif kind == "relax":
        d = replace(d, policy="relaxed1", finance_required=False)
    elif kind == "epoch_only":
        d = replace(d, policy="r0-renamed")
    elif kind == "wrong_scope":
        a = replace(a, scope="archive-only", epoch=1)
        truth = answer("review")
    elif kind == "unverified_stream":
        # Fail closed even if an old successful admission exists.
        integrity = False
        truth = answer("review")
    return initial, (a, b, d, integrity, truth)

def judge(pred, truth, counts):
    counts["queries"] += 1
    counts["exact"] += pred == truth
    if pred == truth:
        return
    if pred[0] == "include":
        counts["wrong_use"] += 1
    if truth[0] == "include" and pred[0] != "include":
        counts["false_refusal"] += 1
    if truth[0] == "review" and pred[0] == "exclude":
        counts["false_zero"] += 1

def run(seed=260211, blocks=16):
    if blocks < 1:
        raise ValueError("blocks must be positive")
    g = random.Random(seed)
    kinds = list(KINDS) * blocks
    g.shuffle(kinds)
    counts = {arm: Counter() for arm in ARMS}
    by_kind = {kind:{arm:Counter() for arm in ARMS} for kind in KINDS}
    history_pass = 0
    for i, kind in enumerate(kinds):
        amount, sibling = g.randrange(1200, 999999), g.randrange(200, 100000)
        initial, final = world(i, amount, sibling, i % 2 == 0, kind)
        a0, b0, c0 = initial
        a, b, c, integrity, truth = final
        # Immutable historical evidence: cancellation is logged day 20 even
        # if separately given effect from day 10; as-known day 15 ignores it.
        later = (20, "cancelled", 0) if kind == "cancel" else (20, a.status, a.amount)
        history_pass += history([(5, "signed", amount), later], 15) == answer("history", ("signed", amount))
        # Both use queries for both phases expose the same documents and model
        # identity to every arm. Only caching/binding differs.
        for arm in ARMS:
            p = Policy(arm)
            p.use(a0, c0)
            p.use(b0, c0)
            warmup = p.calls
            for _ in range(3):
                for f, expected, verified in ((a, truth, integrity),
                                               (b, answer("include", sibling), True)):
                    got = p.use(f, c, verified)
                    judge(got, expected, counts[arm])
                    judge(got, expected, by_kind[kind][arm])
            counts[arm]["validation_calls_after_change"] += p.calls - warmup
            counts[arm]["cache_hits_after_change"] += p.hits
    # Separate failure injection, not counted in the main table: when a
    # trustworthy current snapshot hash/epoch is not in fact guaranteed.
    broken = Policy("bound")
    a, b, c0 = world(0, 200, 300, False, "cancel")[0]
    broken.use(a, c0)
    drift_without_epoch = replace(a, status="cancelled")
    detected_by_content = broken.use(drift_without_epoch, c0)
    # Source returns the pre-cancellation snapshot and omits any gap signal.
    # To the recipient, this is indistinguishable from a genuinely stable order.
    silent = broken.use(a, c0)
    signaled = broken.use(a, c0, integrity=False)
    return dict(seed=seed, worlds=len(kinds), policy_arms=counts,
                by_scenario=by_kind, historical_reads_correct=history_pass,
                fault_injection=dict(version_reuse_with_visible_change=detected_by_content,
                                     silently_stale_snapshot=silent, signaled_gap=signaled))

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--seed", type=int, default=260211)
    cli.add_argument("--blocks", type=int, default=16)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    result = json.dumps(run(args.seed, args.blocks), sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")
