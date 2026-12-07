"""M v0.1: deterministic teaching sketch, not a production authorization service."""
from dataclasses import dataclass
from collections.abc import Callable

Decider = Callable[[dict], str]


@dataclass(frozen=True)
class Capsule:
    id: str
    purpose: str
    sources: tuple[str, ...]
    dependencies: tuple[str, ...] = ()


@dataclass(frozen=True)
class Runtime:
    # In production this is a trusted digest over model, prompt, adapter and tool ABI.
    id: str
    decide: Decider


class Memory:
    def __init__(self):
        self.capsules: dict[str, Capsule] = {}
        self.live_sources: set[str] = set()
        self.receipts: dict[str, Runtime] = {}

    def add(self, capsule: Capsule):
        if (capsule.id in self.capsules or not capsule.sources
                or any(d not in self.capsules for d in capsule.dependencies)):
            raise ValueError("new ID, evidence, and previously registered dependencies required")
        self.capsules[capsule.id] = capsule

    def eligible(self, cid: str, purpose: str) -> bool:
        c = self.capsules[cid]
        return (c.purpose == purpose
                and set(c.sources) <= self.live_sources
                and all(self.eligible(d, purpose) for d in c.dependencies))

    def admit(self, cid: str, purpose: str, runtime: Runtime, probes: list[tuple[dict, str]]) -> bool:
        self.receipts.pop(cid, None)
        if not self.eligible(cid, purpose) or {expected for _, expected in probes} != {"share", "deny"}:
            return False
        if any(runtime.decide(dict(case)) != expected for case, expected in probes):
            return False
        self.receipts[cid] = runtime
        return True

    def read(self, cid: str, purpose: str, runtime: Runtime, case: dict) -> str:
        if self.receipts.get(cid) is not runtime or not self.eligible(cid, purpose):
            return "blocked"
        return runtime.decide(dict(case))

    def revoke(self, source: str):
        self.live_sources.discard(source)
        # Remove dependent receipts, not only the original item. A restored source
        # must be separately authorized; this old receipt cannot become valid again.
        for cid in tuple(self.receipts):
            if not self.eligible(cid, self.capsules[cid].purpose):
                del self.receipts[cid]


def conservative(case):
    flags = ("signed", "member", "current")
    return "share" if all(case.get(f) is True for f in flags) else "deny"


def setup():
    m = Memory()
    m.live_sources.update({"signed-policy-v1", "approved-examples"})
    p = "order-summary"
    m.add(Capsule("policy:v1", p, ("signed-policy-v1",)))
    m.add(Capsule("rule:v1", p, ("approved-examples",), ("policy:v1",)))
    yes = {"signed": True, "member": True, "current": True}
    probes = [(yes, "share")] + [(yes | {flag: False}, "deny") for flag in yes]
    return m, p, probes


if __name__ == "__main__":
    m, purpose, probes = setup()
    rule = "rule:v1"
    old = Runtime("predecessor", conservative)
    bad = Runtime("successor-forgets-exceptions", lambda case: "share" if case["signed"] else "deny")
    good = Runtime("successor-keeps-exceptions", conservative)
    print("Predecessor admission:", m.admit(rule, purpose, old, probes))
    print("Successor cannot reuse receipt:", m.read(rule, purpose, good, probes[0][0]))
    print("Exception-blind successor:", m.admit(rule, purpose, bad, probes))
    print("Correct successor:", m.admit(rule, purpose, good, probes))
    print("Before revocation:", m.read(rule, purpose, good, probes[0][0]))
    m.revoke("signed-policy-v1")
    print("After revocation:", m.read(rule, purpose, good, probes[0][0]))
