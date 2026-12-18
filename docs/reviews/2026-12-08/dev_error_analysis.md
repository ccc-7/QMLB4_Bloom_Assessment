# Four-method Dev error review

Exploratory agreement with candidate labels. Not human-gold accuracy.

Source run: `outputs/20261207T072409Z_c96cca01`. Same ordered 32 IDs verified against report; 128 rows. Source SHA-256: `53a31bff8c2ff29458294d87974a39a2ee23fe52309e72a112cb7ef3fe7350f2`. Only train/example and Dev text was selected; no Test content analyzed.

## Outcomes (denominator 32 per method)

| Method | Matches | Nonmatching OK | Abstained | Failed | Invalid |
|---|---:|---:|---:|---:|---:|
| Verb Rule | 0 | 2 | 30 | 0 | 0 |
| TF-IDF + Linear SVM | 25 | 7 | 0 | 0 | 0 |
| Qwen Zero-shot | 21 | 11 | 0 | 0 | 0 |
| Qwen Few-shot | 18 | 14 | 0 | 0 | 0 |

Failed combines request/parser errors at contract level; qwen_trace attempts/final status are the attribution source. No failed rows occur in this run. Nonmatching OK predictions are candidate disagreements, not proven semantic errors.

## Pairwise hit sets

### Verb Rule / TF-IDF + Linear SVM

Common (0): 

Only Verb Rule (0): none

Only TF-IDF + Linear SVM (25): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2020-COA-013, Q408-2021-CN-039, Q408-2021-COA-012, Q408-2021-COA-043a, Q408-2021-COA-043b, Q408-2021-DSA-003, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2022-COA-044b, Q408-2022-COA-044c, Q408-2022-DSA-004, Q408-2022-DSA-011, Q408-2022-OS-023, Q408-2023-CN-039, Q408-2023-CN-040, Q408-2023-OS-028, Q408-2023-OS-045a, Q408-2024-DSA-006, Q408-2024-DSA-041

### Verb Rule / Qwen Zero-shot

Common (0): 

Only Verb Rule (0): none

Only Qwen Zero-shot (21): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2021-CN-039, Q408-2021-COA-043a, Q408-2021-COA-043d, Q408-2021-DSA-003, Q408-2021-DSA-009, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-013, Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2022-COA-044b, Q408-2022-DSA-004, Q408-2022-OS-024, Q408-2023-CN-039, Q408-2023-OS-045a, Q408-2024-DSA-006, Q408-2024-DSA-041

### Verb Rule / Qwen Few-shot

Common (0): 

Only Verb Rule (0): none

Only Qwen Few-shot (18): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2021-CN-039, Q408-2021-COA-043a, Q408-2021-COA-043d, Q408-2021-DSA-003, Q408-2021-DSA-009, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-013, Q408-2022-COA-044b, Q408-2022-DSA-004, Q408-2022-OS-024, Q408-2023-CN-039, Q408-2023-OS-045a, Q408-2024-DSA-041

### TF-IDF + Linear SVM / Qwen Zero-shot

Common (17): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2021-CN-039, Q408-2021-COA-043a, Q408-2021-DSA-003, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2022-COA-044b, Q408-2022-DSA-004, Q408-2023-CN-039, Q408-2023-OS-045a, Q408-2024-DSA-006, Q408-2024-DSA-041

Only TF-IDF + Linear SVM (8): Q408-2020-COA-013, Q408-2021-COA-012, Q408-2021-COA-043b, Q408-2022-COA-044c, Q408-2022-DSA-011, Q408-2022-OS-023, Q408-2023-CN-040, Q408-2023-OS-028

Only Qwen Zero-shot (4): Q408-2021-COA-043d, Q408-2021-DSA-009, Q408-2022-COA-013, Q408-2022-OS-024

### TF-IDF + Linear SVM / Qwen Few-shot

Common (14): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2021-CN-039, Q408-2021-COA-043a, Q408-2021-DSA-003, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-044b, Q408-2022-DSA-004, Q408-2023-CN-039, Q408-2023-OS-045a, Q408-2024-DSA-041

Only TF-IDF + Linear SVM (11): Q408-2020-COA-013, Q408-2021-COA-012, Q408-2021-COA-043b, Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2022-COA-044c, Q408-2022-DSA-011, Q408-2022-OS-023, Q408-2023-CN-040, Q408-2023-OS-028, Q408-2024-DSA-006

Only Qwen Few-shot (4): Q408-2021-COA-043d, Q408-2021-DSA-009, Q408-2022-COA-013, Q408-2022-OS-024

### Qwen Zero-shot / Qwen Few-shot

Common (18): Q408-2018-CN-033, Q408-2018-DSA-003, Q408-2018-OS-026, Q408-2021-CN-039, Q408-2021-COA-043a, Q408-2021-COA-043d, Q408-2021-DSA-003, Q408-2021-DSA-009, Q408-2021-DSA-011, Q408-2022-CN-033, Q408-2022-COA-012, Q408-2022-COA-013, Q408-2022-COA-044b, Q408-2022-DSA-004, Q408-2022-OS-024, Q408-2023-CN-039, Q408-2023-OS-045a, Q408-2024-DSA-041

Only Qwen Zero-shot (3): Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2024-DSA-006

Only Qwen Few-shot (0): none

Globally exclusive hits (one method matches, all others do not):

- Verb Rule: none
- TF-IDF + Linear SVM: Q408-2020-COA-013, Q408-2021-COA-012, Q408-2021-COA-043b, Q408-2022-COA-044c, Q408-2022-DSA-011, Q408-2022-OS-023, Q408-2023-CN-040, Q408-2023-OS-028
- Qwen Zero-shot: none
- Qwen Few-shot: none

## Class-level matches / support

Each denominator is the actual number of candidate-class items, not successful predictions only.

| Candidate class | Support | Verb Rule | TF-IDF + Linear SVM | Qwen Zero-shot | Qwen Few-shot |
|---|---:|---:|---:|---:|---:|
| Remember | 4 | 0/4 | 2/4 | 4/4 | 4/4 |
| Understand | 7 | 0/7 | 4/7 | 1/7 | 1/7 |
| Apply | 17 | 0/17 | 17/17 | 13/17 | 10/17 |
| Analyse | 2 | 0/2 | 1/2 | 2/2 | 2/2 |
| Evaluate | 1 | 0/1 | 0/1 | 0/1 | 0/1 |
| Create | 1 | 0/1 | 1/1 | 1/1 | 1/1 |

## Net differences

SVM vs Zero-shot: 8 SVM-only minus 4 Zero-shot-only = net +4 (25 vs 21), with 17 shared hits. These are set differences, not four isolated SVM victories.

Few-shot vs Zero-shot: 0 gains, 3 losses = net -3 (18 vs 21). Lost IDs: Q408-2022-COA-016, Q408-2022-COA-044a, Q408-2024-DSA-006. Each moves Apply -> Analyse against candidate Apply. No item newly matches under Few-shot; nonmatching-to-nonmatching changes must not be called gains.

## Six traceable cases

### Q408-2021-COA-012

Candidate label: **Apply** (not gold).

Question:

```text
In the global TOP500 ranking published in 2017, China's Sunway TaihuLight supercomputer retained first place with a floating-point computing speed of 93.0146 PFLOPs. Approximately how many floating-point operations can it perform per second?
A. 9.3 x 10^13
B. 9.3 x 10^15
C. 9.3 x 10^15 (9.3 times ten million yi, yi=10^8)
D. 9.3 x 10^16 (9.3 yi times yi, yi=10^8)
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Apply; ok

Evidence:
```text
 per second?
A. 9.3 x 10^13
B. 9.3 x 10^15
C. 9.3 x 10^15 (9.3 times ten million y
```
Rationale:

The model used the text feature '15' as a positive cue for Apply (TF-IDF times class coefficient = 0.31323). Evidence is copied from Question[229:311]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Remember; ok

Evidence:
```text
Approximately how many floating-point operations can it perform per second?
```
Rationale:

The question asks for a direct numerical conversion of '93.0146 PFLOPs' to scientific notation, where the prefix 'peta-' (P) is defined as 10^15. This requires recalling the standard SI prefix meaning (i.e., that 1 PFLOP = 10^15 FLOPS), not interpreting, applying a multi-step procedure, analyzing relationships, evaluating, or creating. Although unit conversion is sometimes associated with Apply, here the task is purely factual recall of the definition of 'peta-', and the distractors test knowledge of that prefix rather than execution of a method.

**Qwen Few-shot** ? Remember; ok

Evidence:
```text
Approximately how many floating-point operations can it perform per second?
```
Rationale:

The question asks for a direct numerical conversion of '93.0146 PFLOPs' to scientific notation, requiring recall of the prefix 'P' (peta) meaning 10^15. No explanation, application of procedure beyond unit conversion, analysis of components, evaluation, or creation is involved—just retrieval and representation of a standard unit definition.

Review: Observed boundary: numerical unit conversion vs recalling a unit definition. Hypothesis: surface unit knowledge may attract Remember; whether calculation is substantively required needs human review.

### Q408-2021-DSA-009

Candidate label: **Analyse** (not gold).

Question:

```text
An order-3 B-tree has height 3, with the root at level 1. If level 2 contains four keys in total, what is the maximum possible number of nodes?
A. 11
B. 10
C. 9
D. 8
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Apply; ok

Evidence:
```text
ontains four keys in total, what is the maximum possible number of nodes?
A. 11
B. 10
C
```
Rationale:

The model used the text feature 'maximum' as a positive cue for Apply (TF-IDF times class coefficient = 0.144338). Evidence is copied from Question[70:157]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Analyse; ok

Evidence:
```text
If level 2 contains four keys in total, what is the maximum possible number of nodes?
```
Rationale:

The question requires examining the structural constraints of a B-tree (order, height, level-based key distribution) and reasoning about relationships among levels, node capacities, and key counts to determine the maximum number of nodes—this involves breaking down the tree's hierarchical organization and evaluating how keys distribute across nodes at different levels, which aligns with the Analyse level of Bloom's taxonomy.

**Qwen Few-shot** ? Analyse; ok

Evidence:
```text
If level 2 contains four keys in total, what is the maximum possible number of nodes?
```
Rationale:

The question requires decomposing the structural constraints of an order-3 B-tree (i.e., max 2 keys and 3 children per node), reasoning about how keys distribute across levels, inferring node counts from key counts at level 2, and considering height and level numbering to deduce the maximum number of nodes — all involving examination of parts (nodes, levels, keys) and their hierarchical relationships. It goes beyond recall (Remember), explanation (Understand), or direct application of a formula (Apply); it demands structural decomposition and logical inference about tree configuration.

Review: Observed boundary: calculating a constrained B-tree maximum vs analysing structural possibilities. Candidate agrees with Qwen, not SVM. Hypothesis: structural constraint language may explain the reported rationale; it is not proof of internal model reasoning.

### Q408-2022-COA-013

Candidate label: **Remember** (not gold).

Question:

```text
What integer range can 32-bit two's complement represent?
A. -2^32 through 2^31-1
B. -2^31 through 2^31-1
C. -2^32 through 2^32-1
D. -2^31 through 2^32-1
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Apply; ok

Evidence:
```text
omplement represent?
A. -2^32 through 2^31-1
B. -2^31 through 2^31-1
C. -2^32 thro
```
Rationale:

The model used the text feature '31' as a positive cue for Apply (TF-IDF times class coefficient = 0.265648). Evidence is copied from Question[37:119]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Remember; ok

Evidence:
```text
What integer range can 32-bit two's complement represent?
```
Rationale:

The question asks for the standard, factual range of integers representable in 32-bit two's complement format—a piece of declarative knowledge that requires recall of a defined convention, not explanation, application, analysis, evaluation, or creation.

**Qwen Few-shot** ? Remember; ok

Evidence:
```text
What integer range can 32-bit two's complement represent?
```
Rationale:

The question asks for the exact numeric range—specifically the minimum and maximum integers—that can be represented using 32-bit two's complement notation. This requires direct recall of a standard fact taught in computer architecture or data representation: that an n-bit two's complement system represents integers from -2^(n-1) to 2^(n-1)-1, so for n=32, it is -2^31 through 2^31-1. No explanation, application, analysis, evaluation, or synthesis is required; only factual recall suffices to select the correct option.

Review: Observed boundary: recalling a standard integer range vs executing a calculation. Qwen agrees with candidate; SVM does not. Learned numerical/coefficient associations may overgeneralize, but no new SVM fit was authorized for this review.

### Q408-2022-DSA-011

Candidate label: **Understand** (not gold).

Question:

```text
Why might straight insertion sort be chosen instead of quicksort?
I. Most elements are already ordered.
II. There are very few elements to sort.
III. O(1) space complexity is required.
IV. Stability is required.
A. I and II only
B. III and IV only
C. I, II and IV only
D. I, II, III and IV
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Understand; ok

Evidence:
```text
Why might straight insertion sort be chosen
```
Rationale:

The model used the text feature 'why' as a positive cue for Understand (TF-IDF times class coefficient = 0.274295). Evidence is copied from Question[0:43]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Evaluate; ok

Evidence:
```text
Why might straight insertion sort be chosen instead of quicksort?
```
Rationale:

The question asks for a judgment about when to prefer one sorting algorithm over another, requiring comparison against criteria such as input characteristics (nearly sorted, small size), resource constraints (space complexity), and algorithmic properties (stability). Selecting the best option among multiple trade-offs demands evaluation against defined criteria, not just recall or explanation.

**Qwen Few-shot** ? Analyse; ok

Evidence:
```text
Why might straight insertion sort be chosen instead of quicksort?
I. Most elements are already ordered.
II. There are very few elements to sort.
III. O(1) space complexity is required.
IV. Stability is required.
```
Rationale:

The question requires examining the comparative characteristics (time/space complexity, stability, sensitivity to input order) of two sorting algorithms and determining which conditions justify selecting one over the other. This involves breaking down the trade-offs—e.g., recognizing that insertion sort has O(n) best-case time when data is nearly sorted (I), low overhead for small n (II), in-place operation (III), and inherent stability (IV)—and evaluating how each factor relates to algorithm selection criteria. Identifying which subset of statements correctly explains the rationale demands discerning relationships among algorithm properties, which aligns with the Analyse level.

Review: Observed three-way boundary: understanding standard sorting properties vs analysing alternatives vs evaluating a choice. Candidate Understand is itself subject to semantic review. Do not treat the word chosen as sufficient for Evaluate.

### Q408-2022-COA-016

Candidate label: **Apply** (not gold).

Question:

```text
A computer has 32-bit byte-addressed main-memory addresses. Its cache data area is 32 KB, blocks are 64 B, and mapping is eight-way set-associative. How many comparators does the cache have, and how many bits does each compare?
A. 8,20
B. 8,23
C. 64,20
D. 64,23
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Apply; ok

Evidence:
```text
pping is eight-way set-associative. How many comparators does the cache have, and ho
```
Rationale:

The model used the text feature 'many' as a positive cue for Apply (TF-IDF times class coefficient = 0.223776). Evidence is copied from Question[113:197]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Apply; ok

Evidence:
```text
How many comparators does the cache have, and how many bits does each compare?
```
Rationale:

The question requires executing a multi-step procedure involving cache design parameters: calculating number of sets (cache size / (block size × associativity)), deriving tag bits (address bits − index bits − offset bits), and recognizing that an eight-way set-associative cache needs one comparator per way (i.e., 8) comparing the full tag (20 bits in this case, since 32 − log2(number of sets) − log2(64)). This is not mere recall or explanation but application of formulas and structural reasoning to compute specific numeric values.

**Qwen Few-shot** ? Analyse; ok

Evidence:
```text
How many comparators does the cache have, and how many bits does each compare?
```
Rationale:

The question requires decomposing the cache organization—32-bit addresses, 32 KB cache, 64 B blocks, eight-way set-associative—to determine two interdependent structural parameters: number of comparators (tied to associativity and number of sets) and comparison width (tied to tag bits, which requires calculating index and offset bit lengths). This involves identifying and reasoning about relationships among address bits, block size, cache size, and set associativity—not mere recall (Remember), explanation (Understand), or direct application of a single formula (Apply). It demands examining component parts (tag/index/offset), their dependencies, and how they collectively determine comparator count and width—hallmarks of Analyse.

Review: Observed Few-shot regression: SVM/Zero Apply vs Few Analyse. Computing cache quantities from supplied parameters resembles routine procedure; Few-shot rationale emphasizes structural decomposition. The boundary needs independent task-demand review.

### Q408-2024-DSA-006

Candidate label: **Apply** (not gold).

Question:

```text
KMP uses the modified next array for pattern matching. For pattern S="aabaab", when a text character mismatches a character of S, what is the greatest distance S can slide to the right?
A. 5
B. 4
C. 3
D. 2
```

**Verb Rule** ? no prediction; abstained

Evidence:
```text
(none)
```
Rationale:

Abstained: no supported clause-leading action was found in the question.

**TF-IDF + Linear SVM** ? Apply; ok

Evidence:
```text
KMP uses the modified next array for pattern matching. For pattern
```
Rationale:

The model used the text feature 'next' as a positive cue for Apply (TF-IDF times class coefficient = 0.118924). Evidence is copied from Question[0:66]. This is a model text cue, not a semantic proof. Decision scores are not probabilities.

**Qwen Zero-shot** ? Apply; ok

Evidence:
```text
For pattern S="aabaab", when a text character mismatches a character of S, what is the greatest distance S can slide to the right?
```
Rationale:

The question requires the test-taker to execute the KMP algorithm's shift logic using the 'next' (or failure) array — specifically, to compute or recall how far the pattern shifts upon mismatch, which involves applying the algorithm's defined procedure rather than merely recalling a definition (Remember) or explaining its purpose (Understand). The multiple-choice format with numeric options further indicates a procedural calculation is expected.

**Qwen Few-shot** ? Analyse; ok

Evidence:
```text
KMP uses the modified next array for pattern matching. For pattern S="aabaab", when a text character mismatches a character of S, what is the greatest distance S can slide to the right?
```
Rationale:

The question requires examining the internal structure of the KMP algorithm—specifically how the 'modified next array' (i.e., failure function or LPS array) determines the shift distance upon mismatch. Solving it demands decomposing the pattern "aabaab" to compute its LPS array, identifying the longest proper prefix which is also a suffix for each prefix, and then inferring the maximum possible right shift (which corresponds to the largest value in the LPS array or a derived shift rule). This involves breaking down the algorithm’s logic, inspecting relationships between pattern prefixes/suffixes, and reasoning about structural properties—not mere recall (Remember), explanation (Understand), or direct application of a rote procedure (Apply). It aligns with Analyse, as seen in similar candidate examples where pattern/structure decomposition is required.

Review: Observed Few-shot regression: Apply -> Analyse on KMP movement. Procedure execution vs inspecting pattern structure is a plausible boundary, not an established causal explanation.

## Train-example clues and priority improvement

Fixed strategy: first lexicographic train ID per class; six examples below. These are candidate labels, not gold. No experiment varies examples here, so attribution to examples is a hypothesis only.

- Q408-2020-COA-015 [Remember]: Which statement about the TLB and cache is incorrect? A. Both hit rates are related to program locality. B. Both require main-memory access after a miss. C. Miss handling for both can be implemented in hardware. D. Both are composed of DRAM.

- Q408-2019-DSA-002 [Understand]: A tree T is converted to its corresponding binary tree BT. Which traversal of BT produces the same sequence as the postorder traversal of T? A. Preorder B. Inorder C. Postorder D. Level-order

- Q408-2018-COA-015 [Apply]: On a 32-bit, byte-addressable, little-endian computer, the machine code for int i = 0; is C7 45 FC 00 00 00 00. What is the machine code for int i = -64;? A. C7 45 FC C0 FF FF FF B. C7 45 FC 0C FF FF FF C. C7 45 FC FF FF FF C0 D. C7 45 FC FF FF FF 0C

- Q408-2018-DSA-010 [Analyse]: Which pair gives the gaps used in the first and second passes of Shell sort, respectively? A. 3, 1 B. 3, 2 C. 5, 2 D. 5, 3

- q-04b1097b7dc2 [Evaluate]: An isolated compute task takes 4 ms at setting H using 8 W, or 7 ms at setting L using 3 W. Both powers include all energy during execution; ignore energy outside execution. The task has an 8 ms deadline, but execution times can increase by 20 percent. Evaluate which setting should be selected if meeting the deadline is mandatory and minimizing energy is secondary. Discuss the nominal-energy result separately.

- Q408-2021-DSA-041a [Create]: Explain the basic design idea for IsExistEL(MGraph G).

The Analyse example asks for Shell-sort gaps; without its shared context in this list, its
boundary is not independently established. The actual Few-shot payload includes Question Context.
Its algorithm-pass structure is a possible cue for the KMP Apply-to-Analyse loss, but not direct
proof. Apply uses a machine-code transformation; it offers a weaker structural analogue to cache
parameter calculation and sector-field bit counts. Understand uses traversal equivalence;
Evaluate explicitly includes deadline/energy trade-offs, unlike simple property selection.
These structural differences suggest reviewing whether the examples distinguish routine
execution from analysis instead of assuming six-class coverage is enough.

Priority proposed ablation: replace lexicographic selection with a predeclared, train-only,
human-reviewed boundary-aware set (same six-example count, comparable input length). Include
clear execution vs relationship-analysis contrasts and preserve complete context. Freeze prompt,
model/config, dataset and all other parameters. Compare against this original run without changing
its artifacts; report per-ID gains/losses, coverage and candidate agreement, token usage and
independent human task-demand judgments. Because this Dev set already informed the proposal,
any gain is exploratory development, not unbiased confirmation. Do not inspect Test; reserve
independent human-reviewed cases before further tuning. No ablation executed here.

SVM attribution: saved rationales in cases name the positive TF-IDF feature and local weighted
contribution actually recorded at prediction time. This supports a local score contribution only,
not a full explanation or proof of semantic reasoning. No fitted model artifact is saved; a fresh
fit would violate this turn's no-rerun scope, so no new coefficient attribution was manufactured.
Qwen rationales are generated explanations, not verified internal decision traces.

## All Zero-shot / Few-shot prediction changes

These include nonmatch-to-nonmatch changes; only candidate-match changes count as gains/losses.

| ID | Candidate | Zero | Few | Match transition |
|---|---|---|---|---|
| Q408-2022-DSA-011 | Understand | Evaluate | Analyse | False -> False |
| Q408-2022-COA-016 | Apply | Apply | Analyse | True -> False |
| Q408-2022-OS-023 | Understand | Evaluate | Analyse | False -> False |
| Q408-2021-COA-043e | Understand | Apply | Analyse | False -> False |
| Q408-2022-COA-044a | Apply | Apply | Analyse | True -> False |
| Q408-2024-DSA-006 | Apply | Apply | Analyse | True -> False |

Items with any method status/prediction disagreement: 32/32. All-method shared hits: 0/32.
