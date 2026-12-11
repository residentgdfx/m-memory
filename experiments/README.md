# M v0.2 order-accounting mechanism pilot

## Main result: synthetic, deterministic, no LLM

All four arms receive the same authority facts and use the same policy checker. Only the decision-cache key differs. Retrieval and historical viewing are held constant. The recipient identifier changes in half the cases by construction, plus dedicated swap-only cases; this checks receipt scope, **not** a model's ability to interpret text. The 16 scenario families cover valid use, rule change, revocation, reinstatement, uncertainty, amount correction, unrelated changes and a dependent finance revision. Six post-transition queries per world include a control order that should stay valid. Scenario families and outcomes were specified by the author before the released run, are not a blind model benchmark, and share a generator with the implementation.

```sh
python3 -m unittest -v test_demo.py
python3 -m unittest discover -s experiments -v
python3 experiments/admission.py --output /tmp/m-results.json
diff -u experiments/results.json /tmp/m-results.json
```

In the default run (seed 260211): 256 worlds, 1,536 post-transition decisions, 256 separate historical retrievals. Compared with a global watermark cache, 476 → 396 policy calls; both and always-revalidate have identical correct decisions. Reporting work in policy calls is not an end-to-end cost estimate. Never reusing a receipt or using a smaller cache is preferable where these checks are cheap and dependencies or invalidation are difficult to operate. The 'transfer' arm is an intentional failure control, not Evolver. Do not infer capability from the reported exactness on these known, deterministic policy rules.

A separate input fault injects (1) visible changed content with a reused version, (2) a detected feed gap and (3) a silently stale source. Only (3) can sneak through a correctly scoped cache in this pilot, because the relevant state never arrived. For actions, the deployment also needs a consistent read/commit guard and freshness guarantees. This code does not provide either.

## Upstream validation component check

Requires Git, Node 22.12+ and Python 3.10+. Obtain the pinned public repo first; the actual harness is local and does not log in, upload, execute candidate-provided commands, or contact a Hub. Upstream GPL code is used from the separate checkout, not redistributed here.

```sh
git init /tmp/m-evolver-pinned
git -C /tmp/m-evolver-pinned fetch --depth 1 https://github.com/EvoMap/evolver.git db8a47701a831edc97b70e1541dd6d2b79609dae
git -C /tmp/m-evolver-pinned checkout --detach FETCH_HEAD
node experiments/evolver_runner.cjs /tmp/m-evolver-pinned > /tmp/m-evolver-results.json
diff -u experiments/evolver_results.json /tmp/m-evolver-results.json
```

The unmodified `src/gep/validator/sandboxExecutor.js` runs our fixed local probe on 16 current states, once with each prior decision and once with each fixture-correct current decision. Five old decisions remain correct, and 11 fail under changed inputs. All 16 correct pairs pass. This tests an actual upstream component; the test cases, candidate decisions and scheduling are ours. It does not evaluate receipt reuse in a default Evolver workflow, retrieval, Gene selection, the provider, the Hub, or live LLM behavior. The main pilot never calls the upstream component.

## Next falsification experiment

Run real models of at least two independent families in both swap directions and same-model controls. Use fresh, separately labeled cases and equal information (including policies, counterexamples, permissions and revocations), and count all validation, retrieval and repair cost. Compare unmodified Evolver with local validation, Evolver plus the same binding rule, direct revalidation, and M, separately tracking accuracy, false refusals and error during revision. If a plain system with the same check recovers the entire gain, credit the check rather than the memory architecture.

## Additional independently authored diagnostic

[Order Ledger / Two Clocks](independent_fixture/PROTOCOL.md) adds a separate public exercise with 35 scenarios on historical knowledge cuts and delayed cancellation before (simulated) commitment. Its direct revalidation control matches all 35 frozen labels. No LLM or full Evolver run was recorded for this fixture, and the scenarios do not test concurrent transaction atomicity. Use the packets without the labels when preparing a blinded run; reserve a separate sealed set for confirmation.
