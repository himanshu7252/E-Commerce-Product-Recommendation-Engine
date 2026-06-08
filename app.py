# =============================================================================
# app.py — Flask Web Server for the Recommendation Engine
# =============================================================================
# Serves a beautiful web frontend and exposes the recommendation engine
# as REST API endpoints that the frontend JavaScript calls.
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify, request, send_from_directory
from src.data_loader import load_products, load_users, build_category_map, build_rating_map
from src.similarity import get_similar_products, jaccard_similarity
from src.recommender import (
    get_personalized_recommendations,
    get_category_recommendations,
    get_search_based_recommendations,
    get_cart_based_recommendations
)
from src.trie import Trie
from src.report_generator import generate_report

app = Flask(__name__, static_folder="static", template_folder="templates")

# ===== Load all data at startup =====
product_map = load_products()
user_map = load_users()
category_map = build_category_map(product_map)
rating_map = build_rating_map(user_map)

# Build Trie for search
search_trie = Trie()
for p in product_map.values():
    search_trie.insert(p.name)

print(f"[+] Loaded {len(product_map)} products, {len(user_map)} users, {len(category_map)} categories")


# ===== Serve Frontend =====
@app.route("/")
def index():
    return send_from_directory("templates", "index.html")


# ===== API Endpoints =====

@app.route("/api/products")
def api_products():
    """Return all products."""
    products = []
    for pid in sorted(product_map.keys()):
        p = product_map[pid]
        products.append({
            "id": p.id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "tags": sorted(list(p.tags)),
            "avg_rating": p.avg_rating
        })
    return jsonify(products)


@app.route("/api/users")
def api_users():
    """Return all users with summary."""
    users = []
    for uid in sorted(user_map.keys()):
        u = user_map[uid]
        users.append({
            "id": u.id,
            "name": u.name,
            "purchases": len(u.purchase_history),
            "searches": len(u.search_history),
            "cart_items": len(u.cart),
            "ratings_given": len(u.ratings)
        })
    return jsonify(users)


@app.route("/api/user/<user_id>")
def api_user_detail(user_id):
    """Return detailed user information."""
    user_id = user_id.upper()
    if user_id not in user_map:
        return jsonify({"error": "User not found"}), 404

    u = user_map[user_id]
    purchase_details = []
    for pid in u.purchase_history:
        if pid in product_map:
            p = product_map[pid]
            purchase_details.append({"id": p.id, "name": p.name, "price": p.price, "category": p.category})

    cart_details = []
    for pid in u.cart:
        if pid in product_map:
            p = product_map[pid]
            cart_details.append({"id": p.id, "name": p.name, "price": p.price, "category": p.category})

    rating_details = []
    for pid, rating in u.ratings.items():
        if pid in product_map:
            p = product_map[pid]
            rating_details.append({"id": p.id, "name": p.name, "rating": rating})

    return jsonify({
        "id": u.id,
        "name": u.name,
        "purchase_history": purchase_details,
        "search_history": u.search_history,
        "cart": cart_details,
        "ratings": rating_details
    })


@app.route("/api/recommendations/<user_id>")
def api_recommendations(user_id):
    """Get personalized recommendations for a user."""
    user_id = user_id.upper()
    if user_id not in user_map:
        return jsonify({"error": "User not found"}), 404

    user = user_map[user_id]
    top_n = request.args.get("top_n", 10, type=int)

    recs = get_personalized_recommendations(user, product_map, user_map, rating_map, top_n=top_n)

    results = []
    for product, score, breakdown in recs:
        results.append({
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "price": product.price,
            "avg_rating": product.avg_rating,
            "tags": sorted(list(product.tags)),
            "score": round(score, 4),
            "breakdown": {k: round(v, 4) for k, v in breakdown.items()}
        })

    return jsonify({
        "user": {"id": user.id, "name": user.name},
        "recommendations": results
    })


@app.route("/api/category/<category>")
def api_category(category):
    """Get top products in a category."""
    # URL-decode category name
    category = category.replace("-", " ").replace("_", " ")

    # Find matching category (case-insensitive)
    matched = None
    for cat in category_map:
        if cat.lower() == category.lower():
            matched = cat
            break

    if matched is None:
        return jsonify({"error": f"Category '{category}' not found"}), 404

    top_n = request.args.get("top_n", 5, type=int)
    recs = get_category_recommendations(matched, product_map, category_map, top_n=top_n)

    results = []
    for product, score in recs:
        results.append({
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "price": product.price,
            "avg_rating": product.avg_rating,
            "tags": sorted(list(product.tags)),
            "score": score
        })

    return jsonify({"category": matched, "products": results})


@app.route("/api/similar/<product_id>")
def api_similar(product_id):
    """Get similar products for a given product."""
    product_id = product_id.upper()
    if product_id not in product_map:
        return jsonify({"error": "Product not found"}), 404

    target = product_map[product_id]
    top_n = request.args.get("top_n", 5, type=int)
    similar = get_similar_products(product_id, product_map, top_n=top_n)

    results = []
    for product, score in similar:
        common_tags = sorted(list(target.tags & product.tags))
        results.append({
            "id": product.id,
            "name": product.name,
            "category": product.category,
            "price": product.price,
            "avg_rating": product.avg_rating,
            "similarity": round(score, 4),
            "common_tags": common_tags,
            "tags": sorted(list(product.tags))
        })

    return jsonify({
        "target": {
            "id": target.id,
            "name": target.name,
            "category": target.category,
            "tags": sorted(list(target.tags))
        },
        "similar_products": results
    })


@app.route("/api/search")
def api_search():
    """Search products using Trie autocomplete."""
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"query": "", "results": []})

    matched_names = search_trie.autocomplete(query)

    results = []
    for name in matched_names:
        for p in product_map.values():
            if p.name == name:
                results.append({
                    "id": p.id,
                    "name": p.name,
                    "category": p.category,
                    "price": p.price,
                    "avg_rating": p.avg_rating,
                    "tags": sorted(list(p.tags))
                })
                break

    return jsonify({"query": query, "results": results})


@app.route("/api/categories")
def api_categories():
    """Return all category names with product counts."""
    categories = []
    for cat in sorted(category_map.keys()):
        categories.append({
            "name": cat,
            "count": len(category_map[cat])
        })
    return jsonify(categories)


@app.route("/api/stats")
def api_stats():
    """Return engine statistics."""
    return jsonify({
        "total_products": len(product_map),
        "total_users": len(user_map),
        "total_categories": len(category_map),
        "categories": list(sorted(category_map.keys())),
        "dsa_concepts": [
            {"name": "HashMap", "usage": "O(1) product/user lookups", "icon": "🗂️"},
            {"name": "Jaccard Similarity", "usage": "Product tag-based similarity", "icon": "🔗"},
            {"name": "Priority Queue", "usage": "Top-N extraction via heap", "icon": "📊"},
            {"name": "Trie", "usage": "Search autocomplete", "icon": "🔍"},
            {"name": "Sorting (TimSort)", "usage": "Ranking by score", "icon": "📈"},
            {"name": "Collaborative Filtering", "usage": "Co-purchase analysis", "icon": "👥"}
        ]
    })


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("  E-Commerce Product Recommendation Engine")
    print("  Web Interface running at: http://localhost:5000")
    print("=" * 60 + "\n")
    app.run(debug=True, port=5000)
