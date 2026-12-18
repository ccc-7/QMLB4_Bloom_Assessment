# Answer demonstration review

Development cases for the answer analysis module. These are owner-reviewed expectations informed by a worked example. They do not form a blind human gold standard.

## Common task for cases N1–N3

An application stores completed orders in a table. Its only query is
`SELECT * FROM orders WHERE customer_id = ? ORDER BY created_at DESC LIMIT 20`.
There are millions of rows and the query must avoid scanning all orders for a customer.
Choose a B-tree index and justify its column order for this query. Assume the database supports
mixed sort directions in composite indexes and can scan this index in query order.

**N1 answer:**
A composite index on `(customer_id, created_at DESC)`.

**N2 answer:**
I would index `(customer_id, created_at DESC)` because both columns appear in the query
and an index can make retrieval faster.

**N3 answer:**
I would use a composite B-tree index on `(customer_id, created_at DESC)`. The equality condition
on the leading customer_id column locates that customer's contiguous index range. Within that
range, entries are ordered by created_at descending, matching the ORDER BY clause. The database
can therefore start with the newest entries and stop after 20 rather than scan the customer's
entire order history and sort it. SELECT * may still require table lookups for the returned
rows, so this proposal does not claim that the index covers every selected column.

## G1 — Genuinely unavailable context

**Question:** For the network topology and traffic requirements described above, choose the
more suitable routing strategy and justify your choice.

**Provided context:** No preceding topology, candidate strategies or traffic requirements
are supplied in this review case.

**Answer:** I would choose link-state routing because routers can calculate shortest paths
from a shared topology database.

## Owner judgments

**Reviewer:** Taiyu Chen  
**Date:** 2026-12-07

**Primary cognitive demand (N1–N3).** Choose a composite B-tree index for the query and justify how its column order supports filtering by customer, sorting by time, and retrieving the first 20 rows efficiently.

**Primary cognitive demand (G1).** Choose a routing strategy suited to the given network topology and traffic requirements, and justify the choice.

| Case | Expected Answer Bloom | Expected Alignment | Answer evidence (verbatim, with line breaks joined) | Reason / missing information |
| --- | --- | --- | --- | --- |
| N1 | `unknown` | `does_not_demonstrate` | A composite index on `(customer_id, created_at DESC)`. | The answer supplies a plausible index and column order. The result alone leaves the cognitive process uncertain. The required justification for the column order is absent. |
| N2 | `Understand` | `partly_demonstrates` | because both columns appear in the query and an index can make retrieval faster. | The answer links the query columns to a general benefit of indexing. The same explanation would work with the columns reversed. It omits how the leading equality filter, time order, and early stop work together. |
| N3 | `Evaluate` | `demonstrates` | The equality condition on the leading customer_id column locates that customer's contiguous index range. Within that range, entries are ordered by created_at descending, matching the ORDER BY clause. The database can therefore start with the newest entries and stop after 20 rather than scan the customer's entire order history and sort it. | The answer justifies the proposed order using a performance criterion, connecting the customer filter and descending time order to early termination and avoiding an extra sort. |
| G1 | `Understand` | `abstain` | I would choose link-state routing because routers can calculate shortest paths from a shared topology database. | The answer explains a general property of link-state routing. The missing topology, traffic requirements, and candidate strategies prevent a judgment about suitability for the intended scenario. |

## Decisions to carry into the criteria draft

- Judge Answer Bloom from what the answer shows and judge Alignment against the task's stated cognitive demand. Either judgment can remain unavailable independently.
- In a clear task that requires justification as its primary demand, a bare choice can warrant `does_not_demonstrate` even when Answer Bloom is unknown. A relevant but incomplete explanation can warrant `partly_demonstrates`.
- When essential task context is missing, abstain from Alignment while retaining any Answer Bloom supported by the answer.

## Follow-up informed by supervisor feedback

- Examine why the question classifiers disagree and use documented errors to guide improvements.
- Develop the answer analysis to link each required cognitive process to answer evidence and describe missing reasoning.
- Compare model assessments with independent human judgments on the same cases, using these examples to refine the rubric during development.
