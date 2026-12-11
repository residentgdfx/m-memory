# M: Inheriting Experience Without Inheriting Its Authority

A successor-side protocol for associative AI memory

Research proposal and mechanism pilot | Version 0.2 | 11 December 2026

## Abstract

A model upgrade changes the interpreter of an agent's experience. Preserving every note or embedding does not establish that the successor will make the right decision, recognize an exception, or stop using a retracted conclusion. We propose M, a model-independent protocol in which the transferable unit is a scoped, testable memory capsule rather than an isolated passage. A capsule couples a conditional claim or decision rule to its supporting episodes, disconfirming cases, validity interval, permissions, and dependency lineage. The successor can retrieve a capsule immediately if authorized but cannot treat it as validated guidance until it passes recipient-specific behavioral checks. An associative index enables partial cues to recover a pattern; a separate admission and revocation layer determines whether the pattern may guide a decision. We specify the state transitions, give an identifiability counterexample for positive-only summaries, and propose a budget-matched evaluation across model changes, exceptions, and policy reversals. Our claim is not that graphs replace retrieval. It is that verifiable inheritance may be a better objective than faithful recall when accumulated experience must outlive its original interpreter. An offline order-accounting pilot isolates admission from retrieval: recipient- and dependency-bound reuse matches direct revalidation on the scripted decisions while doing fewer repeated validations, but fails if the source supplies a silently stale view. It establishes neither a model-accuracy gain nor superiority to Evolver. The cross-model experiment remains unrun.

## 1. The unit of inheritance

Reproduction transmits genetic material, not a parent's autobiography. Biological inheritance, individual learning and cultural transmission are distinct. An AI system likewise need not rely on external memory alone: architecture, training data, code and model weights all transmit capabilities. The useful analogy is narrower. A successor may inherit a capacity without reliving every episode in which its predecessor acquired it. For AI, can we make that transfer selective, correctable and measurable?

Consider a cataloguing assistant. Its current guidance says that entries dated in the catalog should be sorted by the date of the exhibition, not the acquisition date. A curator adds an exception for travelling exhibitions: use the opening date at the local venue. A new model might retrieve both statements and still apply the travelling rule to a permanent exhibition; it might also repeat the old rule after the curator retracts it. The failure need not be retrieval failure. It may be a failure of scope, interpretation or expiry.

Here, *inheritance* means that transferred experience changes a successor's decisions on fresh cases in the intended direction, relative to the same successor with no transfer. A memory is *portable* only relative to a recipient, task distribution, authority boundary and time. The same artifact can be usable by one model but not another, valid for one institution but not another, correct last year and wrong today. Personal continuity, consciousness, and brain equivalence are not claims of this work.

M specifies (i) a capsule format that couples a transferable conclusion to its limits, (ii) a recipient-side admission and retraction state machine, and (iii) a transfer experiment designed to separate improved retrieval from improved use. A Markdown document, relational database or vector index could implement parts of M. None of those storage choices, on its own, specifies inheritance behavior.

## 2. Precedents and scope of the proposed contribution

Retrieval-augmented generation conditions a generator on retrieved non-parametric information [1]. Graph or linked-memory systems already implement associative recall and evolving organization: HippoRAG 2 uses graph-based retrieval [2]; A-MEM links and updates contextual notes [3]. ExpeL extracts reusable insights from experience [4], and Voyager stores and reuses skills across worlds [5]. Distillation can transfer behavior through a student's training targets without exposing its teacher's parameters at inference time [6]. A locked-rule registry with regression tests is an important non-neural competitor, not a deficient version of M.

Most directly, Goyal and Ray compare long-context histories, retrieval, notes and a fixed-schema graph under model changes, and investigate repairing migration failures with original evidence [7]. Thus neither portability, source retention, nor testing after a model switch is new. The narrower proposed contract is that a particular recipient may **promote** a particular conditional memory to application-guiding status only after behavioral tests of applicability and exception handling, subject to continuously checked rights and dependency state. We evaluate whether this combination adds anything over systems given the same examples, checks and budget. We do not claim priority for any component in isolation or establish superiority by construction.

Ehlers explicitly frames model replacement as selective inheritance of faculties derived from predecessor episodes [8]. Tang et al.'s FGSE tests temporary candidate lessons on transfer, falsification and regression probes before committing them [9]. TRACE addresses admission after a returning agent's environment has changed [10]; MEMOREPAIR withdraws invalidated dependent artifacts before validated repair [11]. M does not originate selective inheritance, counterexample testing, temporal admission or cascading invalidation. It proposes an interoperable receipt that binds those operations to a specific recipient and its authorized evidence view. Against these precedents the open empirical question is whether that binding adds value rather than bookkeeping.

The closest protocol precedent is EvoMap's Genome Evolution Protocol (GEP) [12]. It already makes strategies and case traces portable as Genes and Capsules, supports validation and revocation, and preserves an audit trail. Its Evolver client can run Gene-declared validation locally; a connected Hub also has distinct validation and asset-lifecycle mechanisms [13]. The Evolver study evaluates reusable Genes in multiple model/harness configurations [14]; its selected 320-pair diagnostic set should not be read as a policy-revocation or model-handoff test. Compact strategy transfer is also studied independently in the same research line [15]. Neither memory inheritance nor validating inherited experience is M's novelty.

Shen, Toyoda and Leung already show that retained but revoked memories can still govern behavior and implement a read-time validity guard across backends [16]. Xu et al. separately compare lineage-based full cascade, targeted invalidation and regeneration after source withdrawal [17]. Keeping history without honoring revoked authority, and tracking dependencies to withdraw derived memory, are therefore not new.

The testable question is narrower: does a receipt that binds independently tested exception handling to the successor configuration and the evidence used at action time improve transfer under a fixed budget, beyond these checks taken individually? M treats approval to act as a local condition of each use, distinct from whether a candidate may be found or whether its history remains readable. The outcome would still count in favor of the simpler system if GEP plus a typed authorization check, without the rest of M, delivers the same assurance and cost. Ordinary versioned authorization caches are therefore a central control, not a straw baseline.

## 3. An associative ledger of capsules

### 3.1 Objects and invariants

Let $E$ be a ledger of externally observed episodes. Each episode has a source identifier, observation time, valid time or interval where known, permitted audience and purposes, and a pointer to evidence. An agent's inference is not recoded as an observation. Authority is supplied by the surrounding application, not inferred from a document that asks to be obeyed.

A capsule $c$ has the fields:

| Field | Meaning |
|---|---|
| Identity and type | Stable opaque ID; version; observation, claim, conditional rule, or correction. |
| Payload | A typed proposition or a guard, conclusion and explicit fallback. |
| Applicability | Domain, required features, effective interval, permitted audience and purpose. |
| Evidence | Permission-checked links to supporting episodes and boundary or counterexample episodes. |
| Lineage | Typed links: supports, contradicts, specializes, supersedes, derived-from. |
| Test contract | Allowed response classes, acceptance criteria, and evaluator identity; no secret answer key. |

The exposition uses simple guards such as “travelling exhibition AND local opening date verified.” A free-text guard must be operationalized before automatic admission; if this cannot be done, the capsule stays evidence-only. For portable actions, conclusions are declarative decision classes such as “choose local-opening-date,” not executable scripts, tool calls or grants of authority. A model may recommend an operation; an independent application layer decides whether that operation is permitted. M does not copy credentials or expand permissions.

The association graph may contain cycles; derivation edges must form a directed acyclic graph so support can be recomputed. Distinct alternatives are represented explicitly: if a conclusion can be justified by either of two independent sets of evidence, removal of one set does not erase the other. Provenance labels alone do not establish independence. Copies of a single memo count as one origin. Signed or otherwise authenticated provenance establishes the origin, not its truth.

For a principal $u$, purpose $p$ and time $t$, first restrict the store to the authorized view $G_{u,p,t}$. Restrict before traversal, vector search and ranking to avoid using a hidden event to change a visible answer. Derived summaries do not become public merely because their original text was paraphrased. A conservative default gives each derivation the intersection of its sources' permissions; approved declassification, if any, is a separately governed operation. Historical queries must distinguish “what applied then?” from “what were we entitled to know then?”; combining the two clocks silently creates hindsight leakage.

### 3.2 Recall, consolidation and forgetting

A query seeds the visible graph through any combination of lexical matches, entity identifiers and embedding neighbors. For one implementable association kernel, let $s$ be a normalized seed distribution, $P$ a row-stochastic transition matrix over visible, typed support and specialization edges, and $0<\alpha<1$. Compute

$$
a_{k+1}=(1-\alpha)s+\alpha P^\top a_k .
$$

Dangling rows reset to $s$. Cap traversal depth or stop at a prespecified residual tolerance. Contradiction and supersession are *not* negative probabilities: collect those relations separately after candidate generation, and enforce their constraints before a result is consumed. Thus high association is neither a probability of truth nor permission to act. As an example, the cue “Madrid stop” can recover a travelling exhibition, its local-opening rule and a conflicting acquisition-date assertion without requiring that all records contain the query words. The mechanism is inspired by pattern completion and competition; it is not a simulation of a hippocampus.

During consolidation, a writer proposes a rule only when a repeated decision or an authoritative correction warrants the storage cost. It records the smallest support set it can justify, an explicit scope and at least one known boundary. Observed boundaries are distinguished from constructed probes; a synthetic example cannot become independent evidence of truth. When no boundary is known, the writer marks it unknown rather than inventing one. Evidence-only episodes are often the right endpoint. Infrequent retrieval can reduce index priority but is not evidence of falsity. Expiry or withdrawal of authority, by contrast, must prevent use even if a memory was accessed moments ago.

When an authorized correction arrives, invalidate affected receipts immediately; recompute affected derivations through the reverse index. An explicit supersession within a defined scope can close an old validity interval. Incompatible assertions without an authorized precedence rule remain disputed: show the conflict or abstain rather than averaging it away. Actual erasure requires deleting or expiring payloads, indexes, caches and exports within the operator's control. A tombstone blocks use; it does not prove physical erasure and cannot recall previously disclosed data.

## 4. A handoff, not a copy

A handoff exports only eligible capsules and strictly necessary authorized evidence. It transmits application-independent labels and schema versions, not source-model embeddings as canonical identity. The recipient can rebuild its retrieval index with its own encoder. Unknown schema versions, unmappable actions, broken dependency links or inaccessible evidence prevent promotion; they are not guessed away.

For successor $b$, a receipt is keyed by capsule version, authorized evidence-view fingerprint, recipient model and prompt version, tool/label schema, evaluator version, policy epoch and expiry. The evaluation controller sends fresh inputs without expected answers to $b$, then compares its proposed decision with independent labels. No tools with external side effects are available during replay. Retained witness episodes illustrate what the source meant; **they are not the held-out admission tests**. Replaying canned, visible answers verifies serialization, not transfer.

A minimal gate uses three disjoint strata: positives inside the guard, near-misses just outside it, and cases where required information is missing. If an applicable correction is present, add a reversal stratum. For each stratum $j$, estimate error $e_j$ with $n_j$ prespecified independent test instances; admit only when an upper confidence bound $U_j$ is at most its threshold $\epsilon_j$. Use a family-wise correction across strata if reporting a joint confidence guarantee. For a single stratum with zero observed errors, the exact one-sided binomial upper bound at error probability $\delta_j$ is $1-\delta_j^{1/n_j}$. With three strata, $\delta_j=0.05/3$ and a 10% tolerated error, even a perfect run needs at least 39 independent tests per stratum. Three hand-picked examples would not suffice. When probes share templates or institutions, use independent family-level units or a cluster-based analysis; the binomial bound is inapplicable to correlated replicas.

A valid receipt allows an in-scope capsule to enter the recipient's proposed decision, but never overrides current access controls or a newly detected conflict. With one admissible conclusion, the application may present it as scoped guidance; non-comparable or contradictory conclusions prompt deferral. A model can also fail after admission. Untrusted model outputs therefore carry provenance, and an application that requires a hard guarantee must enforce the relevant constraints outside the model.

Protocol sketch:

```text
handoff(source, recipient, purpose):
    view = source.export_authorized_slice(recipient, purpose)
    for capsule in dependency_order(view):
        status[capsule, recipient] = evidence_only
        if not resolvable(capsule, view): continue
        tests = independent_evaluator.draw_blind_batch(capsule.contract)
        answers = recipient.propose_in_sandbox(tests.inputs, capsule, view)
        if passes_by_stratum(answers, tests.secret_labels):
            issue_version_bound_receipt(capsule, recipient, view)

read(query, principal, purpose, time):
    visible = authorized_view(principal, purpose, time)
    candidates = associate(query, visible)
    check_scope_time_conflicts_and_dependencies(candidates, visible)
    apply_only_with_current_receipt_or_defer()
```

Receipts expire on material recipient, evidence or policy changes. Policy and evidence lookup at use time remain mandatory: asynchronous cleanup alone leaves a window for stale guidance. For an action with side effects, atomically check the bound read set (or a conservative shared revision) against the same authoritative state that commits the effect. If that check cannot be made, the protocol must not claim protection against a concurrent revocation. Retaining historical evidence is subordinate to the permission and deletion rules of the application. Fine-grained lineage narrows revalidation but costs storage and engineering. For single-template, deterministic business rules with authoritative formal specifications, a rule engine may be cheaper and better. For creative preferences without defensible labels or varied counterexamples, M should often refrain from promotion.

## 5. Why positive recall is not enough

Let $h_0$ and $h_1$ be equally likely rules on a binary context $x$. Both satisfy $h_0(0)=h_1(0)=0$, but $h_0(1)=0$ and $h_1(1)=1$. Suppose the exported representation has the same distribution under the two worlds because the source kept only examples at $x=0$, and the recipient has no other world-specific information. On test context $x=1$, any recipient has expected correctness $1/2$ if forced to choose. To see this, if it chooses 1 with probability $q$ in one world, observational equivalence forces the same $q$ in the other; averaging gives $[(1-q)+q]/2$. An independently labelled distinguishing witness eliminates that ambiguity in this noiseless two-rule family. Abstention avoids a forced error but does not recover the missing distinction.

This is a sufficiency counterexample, **not** a theorem that M outperforms retrieval. A single sentence, an SQL row, or a retrieval system supplied with the distinguishing case could encode exactly the same bit. M's wager is practical: making boundaries and recipient validation mandatory for promotion may preserve those distinctions more reliably at fixed cost. An equally resourced competing system that matches it would undermine the architectural claim.

Worked example. The successor receives (a) the normal exhibition-date rule, (b) the local-opening exception, (c) an acquisition-date record that is evidence about ownership rather than scheduling, and (d) an explicit fallback to “ask curator” when local opening is unverified. On a new travelling exhibition with both dates, the expected answer is local opening. On a permanent exhibition the exception must not fire. A travelling exhibition with no verified local date must be deferred, even if a plausible date occurs in an old memo. If the curator withdraws the local-opening exception, its receipt becomes invalid. A new rule is not assumed until supplied and admitted. These are specified outcomes in an invented example, not observations from a deployed model.

## 6. An experiment that can falsify M

Freeze the following protocol and release its generator, fixed splits, prompts, exact model revisions and scoring scripts before inspecting evaluation outputs. The central task is *behavioral inheritance under model change*, not verbatim recovery of a note.

1. **Worlds and splits.** Generate 120 independent public, fictional institutions, each with random identifiers, a hidden policy for cataloguing exhibitions or routing service tickets, an authority hierarchy, exception branches and one timed revision. Randomize labels to prevent world knowledge from supplying answers. Stratify branches, including missing authority and withdrawal. Split world families into 40 development and 80 locked evaluation worlds. Acquisition episodes, admission probes and final tests must have disjoint templates and objects; reset recipient state between conditions. Rotate which domain is held out to test whether performance depends on a single schema.
2. **Transfers.** Select at least two independently trained, pinned model families, called A and B. Test A→A and B→B as same-model controls plus A→B and B→A; a third family is desirable for an unseen reader. Evaluate both immediate transfer and a subsequent policy change. Report directions separately before aggregating. Pure retrieval/answering, tool-label remapping, and multi-step conditional decisions are separate task strata.
3. **Comparators.** Use: no transfer; raw authorized history; concise Markdown notes; hybrid lexical/dense retrieval with reranking; linked/graph memory; a typed registry plus a rule interpreter; M without boundary cases, fresh admission or live revocation, ablated separately. Add Evolver with actual local validation [13], Evolver with an extra recipient/policy/evidence binding, an adapted falsification-gated writer [9] and a temporal re-entry layer [10]; report what was reproduced versus adapted. Include the strongest graph/retrieval baseline with the same witnesses, admission queries and revocation feed as M, and a read-time guard baseline [16]. Cross a semantic replay check with a current-facts gate in a 2 × 2 ablation to distinguish learning a procedure from merely enforcing a known rule. Allow every method the same tuning allocation and rights checks. Neither the reference tool with no receipt nor a fixed top-k vector store alone is a sufficient baseline.
4. **Budgets.** Equalize availability of source events and probe labels. Fix the same hard floors and ceilings for context, serialized storage and total billed model calls/tokens, including writing, migration, index construction, admission and reading. Report retrieval latency, storage and compute separately, and plot cost versus utility across several budgets rather than converting incompatible resources into a single invented score. At small budgets a system that cannot qualify a capsule must abstain; flag this explicitly.
5. **Metrics.** Primary: macro-averaged exact decision accuracy on fresh, authorized post-swap cases, counting “defer” as correct only where the oracle requires it. Measure the paired improvement over the same recipient without transfer and the strongest tuned alternative. Secondary: error on near-misses, stale-rule-use rate after withdrawal, coverage versus error among answered cases, source attribution precision, and time/cost to restore performance after a change. Test two-tenant noninterference by changing only an inaccessible tenant's record and checking whether deterministic authorized outputs change; compare output distributions under stochastic decoding. Passing finite probes does not establish absence of leakage.
6. **Inference and stopping rule.** Resample independent worlds, not individual prompts, for paired bootstrap intervals; keep model direction and domain visible. Preselect the comparison on development data. As an illustrative decision rule, demand at least a five-percentage-point absolute gain over the selected strongest baseline, a paired 95% interval excluding zero, and no increase above one point in stale-rule use, supported by an upper confidence bound for that difference. Report on ordinary fact lookup even if M loses. If the strongest budget-matched baseline ties M, if gains disappear once probe costs are charged, or if coverage falls enough to erase the accuracy gain, reject the practical advantage in the tested regime. The numbers above are design choices, not achieved scores or universal safety thresholds.

A later field study could use opt-in workflows with explicit rights and independently labelled exceptions. It would address limitations of synthetic worlds: real policies are incomplete, correlated and contested, and novel tasks often lack an oracle. Multiple model pairs still would not establish universal portability. No private production traces are needed for the initial experiment.

## 7. Mechanism pilot: orders that remain readable but no longer count

This offline Python experiment is an engineering comparison, not a model benchmark. All arms see the same authorized order, policy and evidence state, the same explicit freshness signal, and the same deterministic local validator. There is no learned retrieval, language model, network or live effect. A recipient identifier change approximates only cache invalidation on replacement, not a change in reasoning behavior. The 256 synthetic worlds are permutations and amount variations of 16 scripted scenarios; repeated queries are not independent experimental samples.

Each world starts with two orders and an initial validation. It changes one condition and queries both orders three times. Interventions include order cancellation and reinstatement, a changed amount, policy tightening or relaxation, evidence ambiguity, an unrelated change, a recipient swap, change to a finance approval without editing the order, and a detected freshness gap. Wrong inclusion includes a wrong amount; false refusal covers an order that should have counted. A separate read of what was known before a later event demonstrates that old evidence can remain accessible without giving it current authority. History uses the same read function across all arms and is not a differentiator.

| Admission arm | Exact decisions / 1,536 | Wrong uses | False refusals | Revalidations after transition |
|:--|--:|--:|--:|--:|
| Transfer the previous validation decision | 1,056 | 432 | 48 | 0 |
| Cache by recipient, policy and global watermark | 1,536 | 0 | 0 | 476 |
| Bind cached decisions to the observed read set | 1,536 | 0 | 0 | 396 |
| Revalidate each time from current facts | 1,536 | 0 | 0 | 1,488 |

The read-set cache ties the strong controls on decision accuracy. It uses 80 fewer local validation calls than global invalidation (16.8%) in this constructed workload, mostly because unrelated changes need not force a repeat. Calls exclude warm-up and do not account for the cost of loading and authenticating current evidence, computing dependency keys, or operating the store. The reduction is workload-dependent, is not a latency or token result, and can be reproduced by ordinary memoization on the same keys. It is not evidence that memory capsules outperform a rule engine. The first arm is deliberately missing revalidation after transfer; it is not Evolver.

When content changes but its producer accidentally reuses a record version, complete observed dependencies invalidate the cached decision. If an authoritative source silently serves the old state with no freshness signal, the cache can still admit a canceled order; with an explicit gap it defers. In the silent case neither history nor a receipt contains the missing fact. Accordingly, the application needs trustworthy source revisions/freshness and, for writes, an action-time guard; the pilot does not implement either service. The code and original output are released with the paper.

As a separate component check, we invoked the unmodified local command runner that the pinned Evolver validator uses [13]. A benchmark-authored, fixed script checked 16 representative current states. It rejected 11 outdated prior decisions and accepted all 16 fixture-correct decisions. This shows that an existing validator already rejects stale advice when supplied with updated assertions or evidence; there is no claim that M alone can. It does not exercise Evolver candidate selection, deployment, the Hub, or an agent making a new decision. In this check, the correct current decision is an input, not an observed LLM output.

## 8. Boundaries and implications

M is strongest where the world can furnish new evidence and timely corrections. Its weakest point is the evaluator: tests generated from an erroneous capsule can reward an agent for repeating the error. Independently maintained labels, hidden splits, negative controls and periodic audit reduce but do not eliminate this risk. A compromised writer can poison many descendants; dependency tracking helps find and disable descendants, not certify that an unobserved falsehood never entered the store. A recipient may pass probes through superficial cues or interpret an unseen query differently. Unseen policy drift can invalidate admission immediately.

Inheritance also has a non-negotiable negative capability: the ability *not* to transmit something. Known permissions, revoked purposes and evidentiary uncertainty are not peripheral metadata; they bound what the successor is allowed to know or do. No protocol can retract plaintext already copied by an uncontrolled recipient, erase information embedded in a model it does not control, or treat a database test as proof of complete forgetting.

A useful memory interface should answer three questions separately: What does this experience suggest? Where does that suggestion stop? What evidence shows that this recipient can tell the difference? If a future experiment finds those questions can be answered as well by a short note and a test suite, the lesson is to use the simpler system. If not, the object worth standardizing may be the inheritance contract rather than the memory file.

## Appendix A. Executable reference example

The accompanying Python sketch exercises five deterministic checks: a successor cannot reuse a predecessor's receipt; a rule that misses counterexamples is rejected; admission requires both positive and negative probes; a scope mismatch blocks reuse; and revoking a source invalidates its dependent receipt without automatically reviving it when the source is restored. Run `python -m unittest -v test_demo.py` to reproduce these checks. The sketch does not implement graph retrieval, statistical admission, or production access control. These checks are not measurements of LLM retention or comparative effectiveness.

## Appendix B. Reproduction

Run `python3 experiments/admission.py --output /tmp/m-results.json` and compare the file with `experiments/results.json`. The default seed is 260211, with 16 repeats per scenario family. The optional native-component check is reproduced separately; see the repository’s experiment instructions.

## References

1. Lewis et al. (2020). [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
2. Gutiérrez et al. (2025). [From RAG to Memory: Non-Parametric Continual Learning for Large Language Models](https://arxiv.org/abs/2502.14802).
3. Xu et al. (2025). [A-MEM: Agentic Memory for LLM Agents](https://arxiv.org/abs/2502.12110).
4. Zhao et al. (2023). [ExpeL: LLM Agents Are Experiential Learners](https://arxiv.org/abs/2308.10144).
5. Wang et al. (2023). [Voyager: An Open-Ended Embodied Agent with Large Language Models](https://arxiv.org/abs/2305.16291).
6. Hinton, Vinyals and Dean (2015). [Distilling the Knowledge in a Neural Network](https://arxiv.org/abs/1503.02531).
7. Goyal and Ray (2026). [Does Your Agent's Memory Survive a Model Upgrade? A Controlled Study of Memory Portability](https://arxiv.org/abs/2609.05339). Preprint.
8. Ehlers (2026). [Inherited, Not Remembered: Lifecycle Consolidation for Successor Language Agents](https://doi.org/10.5281/zenodo.21053288). Zenodo preprint.
9. Tang et al. (2026). [When Should Agents Remember? Falsification-Gated Self-Evolution for LLM Agents](https://arxiv.org/abs/2611.14326). Preprint.
10. Xiong et al. (2026). [TRACE: Governing Memory Validity in Evolving Multi-Agent Systems](https://arxiv.org/abs/2609.33517). Preprint.
11. Zhao et al. (2026). [MEMOREPAIR: Barrier-First Cascade Repair in Agentic Memory](https://arxiv.org/abs/2605.07242). Preprint.

12. EvoMap. [How it works: GEP, validation, and the asset lifecycle](https://evomap.ai/how-it-works). Project documentation, accessed 11 December 2026.
13. EvoMap. [Evolver source, revision db8a477](https://github.com/EvoMap/evolver/tree/db8a47701a831edc97b70e1541dd6d2b79609dae). Upstream software.
14. Zhang et al. (2026). [Evolver: Turning Agent Exploration into Evolving Capabilities](https://arxiv.org/abs/2611.07595). Preprint.
15. Wang, Ren and Zhang (2026). [From Procedural Skills to Strategy Genes: Towards Experience-Driven Test-Time Evolution](https://arxiv.org/abs/2604.15097v4). Technical report.
16. Shen, Toyoda and Leung (2026). [Revoked but Still Authoritative: An Empirical Study of Revocation Enforcement in Agent-Memory Systems](https://arxiv.org/abs/2609.08258v2). NeurIPS PALM Workshop.
17. Xu et al. (2026). [LLM Memory After Source Revocation: Claim Persistence and Targeted Invalidation in RAG](https://arxiv.org/abs/2612.12564v1). TrustAI-BD Workshop.
