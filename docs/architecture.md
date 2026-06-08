# Architecture — E-Commerce Product Recommendation Engine

## System Overview

This document describes the architecture of the E-Commerce Product Recommendation Engine, a DSA-focused project that demonstrates how data structures and algorithms power real-world recommendation systems.

---

## 1. Data Flow Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          INPUT LAYER                                │
│                                                                     │
│   ┌──────────────┐  ┌──────────────┐                                │
│   │ products.json │  │  users.json  │                                │
│   │  25 products  │  │   5 users    │                                │
│   │  5 categories │  │  histories   │                                │
│   └──────┬───────┘  └──────┬───────┘                                │
│          └─────────┬───────┘                                        │
└────────────────────┼────────────────────────────────────────────────┘
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      STORAGE LAYER                                  │
│                    (HashMap / Dictionary)                            │
│                                                                     │
│   ┌──────────────────────┐  ┌──────────────────────────────────┐    │
│   │     product_map      │  │           user_map               │    │
│   │   {id → Product}     │  │  {id → User(history,cart,etc.)}  │    │
│   │   O(1) lookup        │  │  O(1) lookup                     │    │
│   └──────────────────────┘  └──────────────────────────────────┘    │
│                                                                     │
│   ┌──────────────────────┐  ┌──────────────────────────────────┐    │
│   │    category_map      │  │         rating_map               │    │
│   │  {category → [P]}    │  │   {product_id → [(uid, r)]}     │    │
│   └──────────────────────┘  └──────────────────────────────────┘    │
│                                                                     │
│   ┌──────────────────────┐                                          │
│   │   search_trie        │                                          │
│   │   Trie(product names)│                                          │
│   └──────────────────────┘                                          │
└────────────────────┬────────────────────────────────────────────────┘
                     ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    PROCESSING LAYER                                 │
│                                                                     │
│   ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐      │
│   │   Content-Based │  │ Collaborative  │  │  Rating-Based   │      │
│   │   (Jaccard Sim) │  │  (Co-purchase) │  │  (Avg Rating)   │      │
│   │   Weight: 0.35  │  │  Weight: 0.25  │  │  Weight: 0.20   │      │
│   └───────┬────────┘  └───────┬────────┘  └───────┬──────────┘      │
│           │                   │                    │                 │
│   ┌───────┴────────┐  ┌──────┴─────────┐                            │
│   │  Search-Based  │  │  Cart-Based    │                             │
│   │  Weight: 0.10  │  │  Weight: 0.10  │                             │
│   └───────┬────────┘  └──────┬─────────┘                            │
│           └──────────┬───────┘                                      │
│                      ▼                                              │
│   ┌──────────────────────────────────────────────────────────┐      │
│   │          Weighted Score Aggregation                       │      │
│   │   score = 0.35*C + 0.25*Co + 0.20*R + 0.10*S + 0.10*Ca │      │
│   └──────────────────────┬───────────────────────────────────┘      │
│                          ▼                                          │
│   ┌──────────────────────────────────────────────────────────┐      │
│   │          Priority Queue (Max-Heap)                        │      │
│   │          heapq.nlargest(top_n, candidates)               │      │
│   │          Time: O(N log K)                                │      │
│   └──────────────────────┬───────────────────────────────────┘      │
└──────────────────────────┼──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       OUTPUT LAYER                                  │
│                                                                     │
│   ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐      │
│   │ Personalized   │  │ Category-wise  │  │ Similar Products │      │
│   │ Top-N Recs     │  │ Top Products   │  │ (Jaccard)        │      │
│   └────────────────┘  └────────────────┘  └──────────────────┘      │
│                                                                     │
│   ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐      │
│   │ Search Results │  │ Cart-Based     │  │ Text Reports     │      │
│   │ (Trie)         │  │ "You may like" │  │ (outputs/)       │      │
│   └────────────────┘  └────────────────┘  └──────────────────┘      │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. Module Dependency Graph

```
main.py
├── src/data_loader.py ──→ src/models.py
├── src/similarity.py  ──→ src/models.py
├── src/recommender.py ──→ src/similarity.py
│                      ──→ src/data_loader.py
│                      ──→ src/models.py
├── src/trie.py        (independent)
└── src/report_generator.py (independent)
```

---

## 3. Data Structure Details

### HashMap (Python dict)
- **product_map**: `{product_id: Product}` — O(1) random access by ID
- **user_map**: `{user_id: User}` — O(1) user lookup
- **category_map**: `{category: [Product]}` — Group products by category
- **rating_map**: `{product_id: [(user_id, rating)]}` — Inverted index

### Set (Python set)
- `Product.tags`: Set of strings for O(1) membership testing
- Used in Jaccard: `tags_a & tags_b` (intersection), `tags_a | tags_b` (union)

### Priority Queue (heapq)
- `heapq.nlargest(k, candidates, key=score)` — O(N log K)
- More efficient than full sort when K << N

### Trie (Custom implementation)
- Each node: `{char: TrieNode}` children map
- Insert: O(L), Search: O(L), Autocomplete: O(L + K results)

---

## 4. Algorithm Complexity Summary

| Operation | Algorithm | Time | Space |
|-----------|-----------|------|-------|
| Product lookup | HashMap | O(1) | O(N) |
| Jaccard Similarity | Set ops | O(T) | O(T) |
| Content scoring | Jaccard × history | O(H×T) | O(1) |
| Collaborative | User comparison | O(U×P) | O(P) |
| Top-N extraction | Heap (nlargest) | O(N log K) | O(K) |
| Full ranking | TimSort | O(N log N) | O(N) |
| Search autocomplete | Trie DFS | O(L+K) | O(Σ words) |

Where: N=products, T=tags, H=history size, U=users, P=purchases, K=top_n, L=prefix length
