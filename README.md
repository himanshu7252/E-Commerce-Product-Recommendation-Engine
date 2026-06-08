# 🛒 E-Commerce Product Recommendation Engine

<p align="center">
  <strong>A DSA-powered product recommendation system that simulates real-world e-commerce recommendation logic</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/DSA-Algorithms-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Status-Complete-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/License-MIT-purple?style=for-the-badge" />
</p>

---

## 📋 Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [DSA Concepts Used](#dsa-concepts-used)
- [Algorithm Explanation](#algorithm-explanation)
- [Features](#features)
- [Architecture](#architecture)
- [Folder Structure](#folder-structure)
- [Installation & Setup](#installation--setup)
- [How to Run](#how-to-run)
- [Sample Output](#sample-output)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Learning Outcomes](#learning-outcomes)
- [Author](#author)

---

## 🔍 Overview

This project implements a **Product Recommendation Engine** that analyzes user behavior (purchases, searches, cart activity, ratings) and product attributes (category, price, tags) to generate personalized product suggestions — similar to how **Amazon**, **Flipkart**, **Netflix**, and **Myntra** recommend products to their users.

Built as a **DSA Course Project**, it demonstrates practical applications of data structures and algorithms in solving real-world e-commerce problems.

### Simple Explanation
> Imagine a smart shopkeeper who remembers what you bought, what you searched for, and what similar customers liked — then suggests products you'd love. This project builds that "smart shopkeeper" using algorithms.

### Technical Explanation
> The engine ingests user-interaction data and product metadata, computes **Jaccard Similarity** between products, applies **collaborative filtering** via user-product interaction analysis, ranks candidates using a **max-heap (Priority Queue)**, and returns Top-N personalized recommendations. Data is stored in **HashMaps** for O(1) lookups and searched via a **Trie** for autocomplete.

---

## 🎯 Problem Statement

Online e-commerce platforms have thousands of products. Users struggle to discover relevant items. A recommendation engine solves this by:

1. **Analyzing user behavior** — What did the user buy, search, rate, or add to cart?
2. **Computing product similarity** — Which products are similar based on tags/category?
3. **Finding similar users** — What did users with similar tastes purchase?
4. **Ranking and filtering** — Show the most relevant products, excluding already-purchased items.

---

## 📊 DSA Concepts Used

| Data Structure / Algorithm | Usage in Project | Time Complexity |
|---|---|---|
| **HashMap (dict)** | O(1) product & user lookups | O(1) avg |
| **Arrays / Lists** | Store products, histories, recommendations | O(N) traversal |
| **Set** | Tag intersection/union for Jaccard Similarity | O(min(A,B)) |
| **Sorting (TimSort)** | Rank products by recommendation score | O(N log N) |
| **Priority Queue (Heap)** | Extract Top-N recommendations via `heapq.nlargest` | O(N log K) |
| **Trie (Prefix Tree)** | Product search autocomplete | O(L) per query |
| **Jaccard Similarity** | Content-based product similarity | O(T) per pair |
| **Collaborative Filtering** | User-based co-purchase analysis | O(U × P) |
| **Weighted Scoring** | Multi-signal score aggregation | O(1) per product |

---

## 🧠 Algorithm Explanation

### Recommendation Pipeline

```
User Activity Data ──→ HashMap Storage ──→ Score Calculation ──→ Heap (Top-N) ──→ Output
     │                      │                    │                     │
     │                      ▼                    ▼                     ▼
  purchases           O(1) lookup      Jaccard + Collab +       heapq.nlargest
  searches            by product ID    Rating + Search +         O(N log K)
  cart items           or user ID       Cart signals
  ratings
```

### Scoring Formula

```
Total Score = 0.35 × Content Score
            + 0.25 × Collaborative Score
            + 0.20 × Rating Score
            + 0.10 × Search Score
            + 0.10 × Cart Score
```

### Jaccard Similarity

```
J(A, B) = |A ∩ B| / |A ∪ B|

Example:
  Product A tags: {wireless, bluetooth, audio, headphones}
  Product B tags: {wireless, bluetooth, mouse, ergonomic}
  J(A,B) = |{wireless, bluetooth}| / |{wireless, bluetooth, audio, headphones, mouse, ergonomic}|
         = 2/6 = 0.333
```

---

## ✨ Features

- ✅ **25 realistic products** across 5 categories
- ✅ **5 users** with diverse interaction histories
- ✅ **Personalized recommendations** using multi-signal weighted scoring
- ✅ **Category-wise recommendations** ranked by rating
- ✅ **Similar products** using Jaccard Similarity on product tags
- ✅ **Search autocomplete** using Trie data structure
- ✅ **Collaborative filtering** based on co-purchase patterns
- ✅ **Search & cart-based recommendations** using user intent signals
- ✅ **Before/After comparison** — see how activity changes recommendations
- ✅ **Report generation** — formatted text reports saved to `outputs/`
- ✅ **Interactive CLI** with colored output and formatted tables

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        INPUT LAYER                          │
│  products.json   users.json   ratings   search/cart history │
└─────────────────────────┬───────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    STORAGE LAYER (HashMap)                   │
│  product_map {id→Product}  user_map {id→User}               │
│  category_map {cat→[Products]}  rating_map {pid→[ratings]}  │
└─────────────────────────┬───────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                   PROCESSING LAYER                          │
│  Jaccard Similarity → Collaborative Filtering → Weighted    │
│  Scoring → Priority Queue (Max-Heap) → Top-N Extraction     │
└─────────────────────────┬───────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                      OUTPUT LAYER                           │
│  Personalized Recs | Category Recs | Similar Products       │
│  Search Results (Trie) | Reports (TXT)                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Folder Structure

```
E-CommerceProductRecommendationEngine/
│
├── data/                          # Product and user datasets
│   ├── products.json              #   25 products across 5 categories
│   └── users.json                 #   5 users with interaction data
│
├── src/                           # Source code modules
│   ├── __init__.py                #   Package initializer
│   ├── models.py                  #   Product & User data classes
│   ├── data_loader.py             #   JSON loading → HashMap construction
│   ├── similarity.py              #   Jaccard & collaborative similarity
│   ├── recommender.py             #   Core recommendation engine
│   ├── trie.py                    #   Trie for search autocomplete
│   └── report_generator.py        #   Recommendation report generator
│
├── outputs/                       # Generated reports (runtime)
├── docs/                          # Architecture documentation
│   └── architecture.md
├── images/                        # Screenshots for documentation
│
├── main.py                        # CLI entry point
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/E-Commerce-Product-Recommendation-Engine.git
cd E-Commerce-Product-Recommendation-Engine
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## ▶️ How to Run

```bash
python main.py
```

### CLI Menu Options
| Option | Feature | DSA Used |
|--------|---------|----------|
| 1 | View All Products | HashMap traversal |
| 2 | View All Users | HashMap traversal |
| 3 | Personalized Recommendations | Jaccard + Heap + Sorting |
| 4 | Category-wise Recommendations | HashMap + Sorting |
| 5 | Similar Products | Jaccard Similarity |
| 6 | Search Products (Autocomplete) | Trie |
| 7 | View User History | HashMap lookup |
| 8 | Generate Report | File I/O |
| 9 | Before/After Comparison | All signals |

---

## 📸 Sample Output

### Personalized Recommendations
```
🎯 PERSONALIZED RECOMMENDATIONS for Aarav Sharma
──────────────────────────────────────────────────
╒════════╤═══════════════════════════╤════════════╤═══════════╤══════════╤════════╕
│   Rank │ Product                   │ Category   │ Price     │ Rating   │ Score  │
╞════════╪═══════════════════════════╪════════════╪═══════════╪══════════╪════════╡
│      1 │ Web Development Guide     │ Books      │ ₹749.00   │ ⭐ 4.4   │ 0.3880 │
│      2 │ Machine Learning Handbook │ Books      │ ₹899.00   │ ⭐ 4.5   │ 0.3675 │
│      3 │ Wireless Mouse            │ Electronics│ ₹599.00   │ ⭐ 4.2   │ 0.3540 │
╘════════╧═══════════════════════════╧════════════╧═══════════╧══════════╧════════╛
```

### Similar Products (Jaccard Similarity)
```
🔗 PRODUCTS SIMILAR TO: Wireless Bluetooth Headphones
╒════════╤══════════════════╤════════════╤══════════════╤═══════════════════╕
│   Rank │ Product          │ Category   │ Similarity   │ Common Tags       │
╞════════╪══════════════════╪════════════╪══════════════╪═══════════════════╡
│      1 │ Wireless Mouse   │ Electronics│ 0.3750       │ bluetooth,wireless│
│      2 │ Smartphone 128GB │ Electronics│ 0.1250       │ portable          │
╘════════╧══════════════════╧════════════╧══════════════╧═══════════════════╛
```

---

## 📸 Screenshots

> Add screenshots here after running the project:

| Screenshot | Description |
|------------|-------------|
| `images/01_project_folder.png` | Project folder structure |
| `images/02_products_list.png` | All products table |
| `images/03_users_list.png` | All users table |
| `images/04_personalized_recs.png` | Personalized recommendations |
| `images/05_category_recs.png` | Category-wise recommendations |
| `images/06_similar_products.png` | Similar products output |
| `images/07_trie_search.png` | Trie autocomplete search |
| `images/08_user_history.png` | User history view |
| `images/09_report_output.png` | Generated report |

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| Data Storage | JSON files + HashMap (dict) |
| Similarity | Jaccard Similarity (set operations) |
| Ranking | Priority Queue (heapq) + TimSort |
| Search | Trie (Prefix Tree) |
| CLI Tables | tabulate |
| Version Control | Git + GitHub |

---

## 📚 Learning Outcomes

After completing this project, you will understand:

1. **HashMap (Dictionary)** — How O(1) lookups power real-time product catalogs
2. **Sorting Algorithms** — How TimSort ranks products by relevance scores
3. **Priority Queue (Heap)** — How `heapq.nlargest` extracts Top-N efficiently
4. **Trie (Prefix Tree)** — How search autocomplete works behind the scenes
5. **Jaccard Similarity** — How product similarity is calculated using set operations
6. **Collaborative Filtering** — How "users who bought X also bought Y" works
7. **Weighted Scoring** — How multiple signals combine into a single ranking
8. **System Design** — How to structure a modular, data-driven application

---

## 👤 Author

**Your Name**

- GitHub: [@your-username](https://github.com/your-username)
- LinkedIn: [your-profile](https://linkedin.com/in/your-profile)

---

## 📄 License

This project is licensed under the MIT License.

---

<p align="center">Made with ❤️ as a DSA Course Project</p>
