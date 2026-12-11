# M: Inheriting Experience Without Inheriting Its Authority

> Don't inherit trust. Inherit evidence, then demonstrate that you can use it.

M is a research proposal for transferring what an AI agent learned across model upgrades. It asks a harder question than “can the successor retrieve the same note?”: can it make the right decision under a changed context, respect exceptions, and stop relying on a memory once its basis is withdrawn?

- [Research paper (PDF)](M-Memory.pdf) · [Paper source](PAPER.md)
- [中文导读](README.zh-CN.md)
- [Deterministic reference demo](demo.py) · [Order-accounting pilot](experiments/README.md)

The design separates a portable, versioned memory capsule from a successor-bound admission receipt. Capsules link observations, conditional rules, exceptions and source rights; replay evaluates their use on unseen probes. The memory service keeps policy checks outside the model and invalidates dependent artifacts when evidence is withdrawn. Text search and vector search remain useful as candidate discovery; neither is the admission mechanism.

![Evidence, replay, successor admission, and revocation](figure.svg)

## Run the reference demo

Python 3.10+; no dependencies, credentials or network access.

```sh
python demo.py
python -m unittest -v test_demo.py
```

See the [synthetic capsule example](examples/capsule.json) for the proposed interchange fields. The demo is a deterministic executable sketch of the handoff invariants, not an LLM benchmark, security claim, or evidence of a quality lift. The five runnable unit tests exercise these invariants. The paper specifies the experiments that would test the proposal. ## Version 0.2: related work and order-accounting pilot

EvoMap / Evolver already transfers and validates reusable experience. The new pilot asks what happens **after** validation when the recipient, rule or evidence changes. On 1,536 scripted decisions, binding validated reuse to the observed dependencies matched direct revalidation in correctness while reducing repeated validation calls, relative to both direct revalidation and coarse invalidation. A simple versioned cache can match the result; a silent stale source defeats it. An upstream Evolver validation component was also exercised with fixed local checks. This is not a head-to-head comparison of the full systems or a cross-model LLM benchmark. Version 0.2 remains an unreviewed research proposal and mechanism pilot.
