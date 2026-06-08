# =============================================================================
# data_loader.py — Load Data & Build HashMap Indexes
# =============================================================================
# This module reads JSON data files and constructs HashMap (dictionary) based
# indexes for O(1) access to products, users, categories, and ratings.
#
# DSA Concepts:
#   - HashMap (Python dict): O(1) average lookup, insert, delete
#   - defaultdict: Auto-initializes missing keys (avoids KeyError)
#   - Data indexing: Building secondary indexes for fast queries
#
# Real-world parallel:
#   - Database indexing (SQL INDEX)
#   - Redis/Memcached key-value caching
#   - Amazon's product catalog service
# =============================================================================

import json
import os
from collections import defaultdict
from src.models import Product, User


def load_products(filepath: str = None) -> dict:
    """
    Load products from JSON file and build a product HashMap.

    Returns:
        dict: {product_id: Product} — O(1) lookup by product ID

    DSA: Building a HashMap index from raw data.
    Time Complexity: O(N) where N = number of products
    Space Complexity: O(N)

    Example:
        product_map = load_products()
        laptop = product_map["P003"]  # O(1) access
    """
    if filepath is None:
        # Resolve path relative to project root
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        filepath = os.path.join(base_dir, "data", "products.json")

    with open(filepath, "r", encoding="utf-8") as f:
        products_data = json.load(f)

    # Build HashMap: product_id → Product object
    product_map = {}
    for p in products_data:
        product = Product(
            id=p["id"],
            name=p["name"],
            category=p["category"],
            price=p["price"],
            tags=p["tags"],
            avg_rating=p["avg_rating"]
        )
        product_map[product.id] = product  # O(1) insert

    return product_map


def load_users(filepath: str = None) -> dict:
    """
    Load users from JSON file and build a user HashMap.

    Returns:
        dict: {user_id: User} — O(1) lookup by user ID

    DSA: Building a HashMap index from raw data.
    Time Complexity: O(N) where N = number of users
    """
    if filepath is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        filepath = os.path.join(base_dir, "data", "users.json")

    with open(filepath, "r", encoding="utf-8") as f:
        users_data = json.load(f)

    # Build HashMap: user_id → User object
    user_map = {}
    for u in users_data:
        user = User(
            id=u["id"],
            name=u["name"],
            purchase_history=u["purchase_history"],
            search_history=u["search_history"],
            cart=u["cart"],
            ratings=u["ratings"]
        )
        user_map[user.id] = user  # O(1) insert

    return user_map


def build_category_map(product_map: dict) -> dict:
    """
    Build a secondary index grouping products by category.

    Args:
        product_map: {product_id: Product}

    Returns:
        dict: {category_name: [Product, Product, ...]}

    DSA: defaultdict for automatic list initialization.
         Building an inverted index (category → products).
    Time Complexity: O(N) where N = number of products

    Example:
        category_map = build_category_map(product_map)
        electronics = category_map["Electronics"]  # List of all electronics
    """
    category_map = defaultdict(list)

    for product in product_map.values():
        category_map[product.category].append(product)  # O(1) amortized

    return dict(category_map)


def build_rating_map(user_map: dict) -> dict:
    """
    Build an index mapping each product to all ratings it has received.

    Args:
        user_map: {user_id: User}

    Returns:
        dict: {product_id: [(user_id, rating), ...]}

    DSA: Aggregation using defaultdict.
         This is similar to a GROUP BY operation in SQL.
    Time Complexity: O(U * R) where U = users, R = avg ratings per user

    Example:
        rating_map = build_rating_map(user_map)
        p003_ratings = rating_map["P003"]  # [("U001", 4), ("U002", 5)]
    """
    rating_map = defaultdict(list)

    for user in user_map.values():
        for product_id, rating in user.ratings.items():
            rating_map[product_id].append((user.id, rating))

    return dict(rating_map)


def get_average_rating(product_id: str, rating_map: dict) -> float:
    """
    Calculate the average user rating for a product.

    Args:
        product_id: Product ID to look up
        rating_map: {product_id: [(user_id, rating), ...]}

    Returns:
        float: Average rating, or 0.0 if no ratings exist

    Time Complexity: O(R) where R = number of ratings for this product
    """
    if product_id not in rating_map or len(rating_map[product_id]) == 0:
        return 0.0

    ratings = [r[1] for r in rating_map[product_id]]
    return sum(ratings) / len(ratings)
