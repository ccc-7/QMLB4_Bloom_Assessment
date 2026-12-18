# Independent reviewer worksheet

Reviewer: __________  Date: __________

Complete independently before viewing model outputs or discussing with the project owner.
Answer in the displayed order, including R08 before R07; do not read ahead or revise an earlier judgment after viewing a later item.
These are developmental stimuli, not examination marks.

## R01

Question:
```text
In a binary linear error-correcting code with parity-check matrix H, state the definition of the syndrome of a received column vector r. What syndrome is obtained for an error-free codeword?
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
The syndrome is s = H r, calculated over GF(2), so addition is XOR. Every valid codeword c satisfies H c = 0 and therefore has zero syndrome when received without error. A zero syndrome is a code-membership check, not proof that no possible undetectable error occurred.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R02

Question:
```text
In a binary linear error-correcting code with parity-check matrix H, state the definition of the syndrome of a received column vector r. What syndrome is obtained for an error-free codeword?
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
The syndrome is s = H r, calculated over GF(2), so addition is XOR.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R03

Question:
```text
Define an operating-system capability in terms of authority and possession. State its usual two logical components.
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
A capability is an unforgeable token or protected reference that grants authority over an object to its holder. Its logical components identify the object and specify the rights allowed, such as read or invoke. Possession through an authorized transfer enables use of those rights; a bare guessable object name alone is not a capability.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R04

Question:
```text
Define an operating-system capability in terms of authority and possession. State its usual two logical components.
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
A capability is an unforgeable token or protected reference that grants authority over an object to its holder.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R05

Question:
```text
Define cache coherence for multiple cached copies of one memory location. Distinguish its scope from ordering accesses to different locations.
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
Cache coherence requires compatible views of writes to a single location: writes to that location are serialized consistently, and copies obey the coherence protocol so a processor does not retain a permanently conflicting value. It does not by itself specify the ordering of all accesses to different locations. Such cross-location ordering belongs to the memory-consistency model.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R06

Question:
```text
Define cache coherence for multiple cached copies of one memory location. Distinguish its scope from ordering accesses to different locations.
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
Cache coherence requires compatible views of writes to a single location: writes to that location are serialized consistently, and copies obey the coherence protocol so a processor does not retain a permanently conflicting value.
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R08

Question:
```text
State the time and auxiliary-space complexities of your IsExistEL algorithm.
```
Context:
```text
[No shared context supplied]
```
Answer:
```text
Summary of the supplied solution: Scanning the entire adjacency matrix takes O(n^2) time, where n is the number of vertices. Only a fixed number of scalar variables is used, so auxiliary space is O(1).
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R07

Question:
```text
State the time and auxiliary-space complexities of your IsExistEL algorithm.
```
Context:
```text
G is an undirected connected graph with vertex set V and edge set E, |E|>0. If the number of odd-degree vertices is even and no greater than 2, G has a path containing all edges with length |E| (an EL path). G uses this adjacency-matrix type:
typedef struct {
 int numVertices, numEdges; // actual vertex and edge counts
 char VerticesList[MAXV]; // vertex table; MAXV is predefined
 int Edge[MAXV][MAXV]; // adjacency matrix
} MGraph;
Design int IsExistEL(MGraph G), returning 1 if an EL path exists and 0 otherwise.

Implementation supplied for this algorithm:
Transcription of the supplied implementation (comments translated):
int IsExistEL(MGraph G) {
 int degree,i,j,count=0;
 for(i=0;i<G.numVertices;i++) {
  degree=0;
  for(j=0;j<G.numVertices;j++) degree+=G.Edge[i][j]; // vertex degree
  if(degree%2!=0) count++; // count odd-degree vertices
 }
 if(count==0 || count==2) return 1; // EL path exists
 else return 0;
}
```
Answer:
```text
Summary of the supplied solution: Scanning the entire adjacency matrix takes O(n^2) time, where n is the number of vertices. Only a fixed number of scalar variables is used, so auxiliary space is O(1).
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |

## R09

Question:
```text
For a data-structures workload, consider A trie versus a hash set for prefix queries. Required outcome: The service must enumerate every key with a given prefix and also support exact lookup. Compare A: a hash set provides expected constant-time exact lookup but needs an additional index or a full scan for prefix enumeration; with B: a trie follows prefix characters directly and can enumerate the matching subtree, but uses more pointer/node memory. Recommend an option and justify it against the requirement.
```
Context:
```text
Treat the stated requirement as mandatory; discuss trade-offs only where they affect that requirement.
```
Answer:
```text
Choose the trie
```

| Judgment | Your independent entry |
|---|---|
| Primary cognitive demand | |
| Answer Bloom or unknown | |
| Alignment or abstain | |
| Exact answer evidence | |
| Demonstrated reasoning | |
| Missing reasoning or missing context | |
| Rationale | |
| Uncertainty / ambiguity | |
