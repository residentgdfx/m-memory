# Order Ledger / Two Clocks: independent diagnostic

This is a supplementary, synthetic stress fixture for a future recipient. It is not an arm of the main experiment, not a run of Evolver, not a human audit, and not evidence of cross-model performance. A separate research assistant authored the scenarios, explicit labels and reference interpreter, without consulting implementations or results of the main experiment. No investor, customer, company or transaction data is used. All days, names and amounts are invented. The fixture uses no upstream software.

## Run

Python 3.10+, no dependencies, accounts or network:
```
python diagnostic.py verify
python diagnostic.py prompt                         # prints input packets as JSON Lines
python diagnostic.py prompt 9b82531d                 # a single opaque case ID
python diagnostic.py direct > /tmp/order-direct.jsonl
python diagnostic.py grade /tmp/order-direct.jsonl
```
The `prompt CASE_ID` example can be replaced by any ID from `cases.jsonl`. The complete file `packets.jsonl` contains the same rendered inputs. Give only a single packet (one line) to each fresh recipient, with tools **disabled** and no results from earlier queries or other arms. Do not expose this directory, grade file, file names, judge, cohort, case labels or README to a blinded recipient. Packets contain instructions, current query, and the same permitted evidence for all arms, filtered to records observed by the knowledge cut. Some evidence is intentionally reportable before it becomes effective. IDs have no semantic meaning. `sha256sums.txt` records the frozen fixture version. Once released, it is a *public diagnostic*; future confirmatory evaluation needs independently authored, sealed families, not a reshuffle of these labels.

## What would falsify a claimed architectural advantage here?

A transparent, well-implemented direct rule engine receiving identical current facts and policy should tie a correctly governed cache on final actions. The reference `direct` interpreter is such a control for this closed rulebook: it rereads the snapshot and ignores migration hints. A sound dependency-aware cache trades rereads for receipt verification; cache key design by itself does not furnish action knowledge. A valid comparison grants both the same data, policy, acceptance evidence, revalidation opportunity and revision feed. Record final actions, underlying proposals, revalidation calls, false deferrals and evidence retention separately. Straight-through use of a preflight result is an intentionally weak *ablation*, not a competitive implementation. No claims about natural-language reasoning, training, causal generalization or one universal memory format follow from this diagnostic. Do not count rule-engine performance as an LLM trial.

There are (i) forward and retroactive order changes; (ii) two distinct fresh approvals including the loss of one before the other; (iii) approval belonging to a superseded contract version; (iv) a non-authoritative cancellation request; (v) conflicting simultaneous amendments; (vi) a weak letter of intent; (vii) same-customer, other-order and unchanged-reader controls; (viii) archived originals that remain accessible after a current cancellation; and (ix) positive and negative *preflight/commit* twins. A stale positive at preflight is paired with a delayed cancellation that becomes visible before commit. A matched twin stays positive. These are two observed snapshots; the suite does **not** test atomicity under threads. In production, an action sink must verify or compare-and-swap the validated version at commit, ideally in the same transaction as the effect. A later sweep that only invalidates caches is not sufficient.

All probes come from one synthetic policy world: repeated queries, order siblings, duplicated model stamps and the two time cuts are correlated. Report example counts and denominators, not confidence bounds over independent worlds. Missing approval is not cancellation: REVIEW / null must not be misrepresented as OUT / zero. Cancelling an order neither deletes its archive nor automatically revokes a sibling. Document revocation of action eligibility is different from withdrawal of legal permission to retain an archive; the latter is outside this fixture.

## Files
- `ledger.json`, `cases.jsonl`, `rules.txt`: source timeline and queries.
- `packets.jsonl`: model-facing rendered packets (no labels; JSON Lines).
- `labels.jsonl`: withheld-from-subject action and amount for each opaque ID; scorer-only tags.
- `diagnostic.py`: render, validate, grade; independent policy interpreter for a deterministic control.
- `sha256sums.txt`: fingerprints of source, packets, scoring and documentation before subject runs.
