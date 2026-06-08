# =============================================================================
# recommender.py — Core Recommendation Engine
# =============================================================================
# This module is the heart of the project. It combines multiple signals:
#   1. Content-Based Filtering (Jaccard Similarity on product tags)
#   2. Collaborative Filtering (co-purchase patterns)
#   3. Rating-Based Scoring (user and average ratings)
#   4. Search/Cart-Based Recommendations (user intent signals)
#
# Uses a Priority Queue (Max-Heap) to efficiently extract Top-N results.
#
# DSA Concepts:
#   - Priority Queue / Heap: O(N log K) for top-K extraction
#   - HashMap lookups: O(1) product/user access
#   - Sorting (TimSort): O(N log N) for ranking
#   - Weighted scoring: multi-signal aggregation
#
# Real-world parallel:
#   - Amazon's recommendation pipeline
#   - YouTube's video recommendation engine
#   - Spotify's Discover Weekly algorithm
# =============================================================================

import heapq
from collections import defaultdict
from src.models import Product, User
from src.similarity import (
    jaccard_similarity,
    get_similar_products,
    get_collaborative_recommendations
)
from src.data_loader import get_average_rating


# ======================== WEIGHTING CONFIGURATION ========================
# These weights control how much each signal contributes to the final score.
# They must sum to 1.0
CONTENT_WEIGHT = 0.35       # How similar the product is (tags/category)
COLLABORATIVE_WEIGHT = 0.25 # What similar users also bought
RATING_WEIGHT = 0.20        # Product's average rating
SEARCH_WEIGHT = 0.10        # Matches user's search history
CART_WEIGHT = 0.10           # Related to user's cart items
# =========================================================================


def get_personalized_recommendations(user: User, product_map: dict,
                                      user_map: dict, rating_map: dict,
                                      top_n: int = 10) -> list:
    """
    Generate personalized product recommendations for a user.

    This is the MAIN recommendation algorithm that combines all signals.

    Algorithm:
    1. Identify products the user has already interacted with
    2. For each candidate product (not yet interacted):
       a. Content Score: avg Jaccard similarity to user's purchased products
       b. Collaborative Score: from collaborative filtering
       c. Rating Score: normalized average rating
       d. Search Score: tag matches with user's search queries
       e. Cart Score: similarity to products in user's cart
    3. Combine scores using weighted formula
    4. Use Priority Queue (heap) to extract Top-N
    5. Return ranked recommendations

    Args:
        user: Target user
        product_map: {product_id: Product}
        user_map: {user_id: User}
        rating_map: {product_id: [(user_id, rating)]}
        top_n: Number of recommendations to return

    Returns:
        list: [(Product, total_score, score_breakdown), ...] sorted by score

    Time Complexity:
        O(P * T) for content scoring (P products, T tags each)
        O(U * P) for collaborative scoring
        O(N log K) for heap extraction (N candidates, K = top_n)
    Overall: O(P² * T + U * P + N log K)
    """
    # Products the user has already interacted with — O(H) set construction
    interacted = user.get_all_interacted_products()

    # Get collaborative recommendations (pre-computed)
    collab_recs = get_collaborative_recommendations(user, user_map, product_map)
    collab_scores = {product.id: score for product, score in collab_recs}

    # Candidate products: everything the user hasn't interacted with
    candidates = []

    for pid, product in product_map.items():
        if pid in interacted:
            continue  # Skip already-interacted products

        # ----- Signal 1: Content-Based Score -----
        # Average Jaccard similarity between this product and user's purchases
        content_score = _calculate_content_score(product, user, product_map)

        # ----- Signal 2: Collaborative Score -----
        collab_score = collab_scores.get(pid, 0.0)

        # ----- Signal 3: Rating Score -----
        # Normalize rating to [0, 1] range (divide by 5)
        avg_rating = get_average_rating(pid, rating_map)
        if avg_rating == 0:
            avg_rating = product.avg_rating  # Fallback to dataset rating
        rating_score = avg_rating / 5.0

        # ----- Signal 4: Search Score -----
        search_score = _calculate_search_score(product, user)

        # ----- Signal 5: Cart Score -----
        cart_score = _calculate_cart_score(product, user, product_map)

        # ----- Combine Weighted Score -----
        total_score = (
            CONTENT_WEIGHT * content_score +
            COLLABORATIVE_WEIGHT * collab_score +
            RATING_WEIGHT * rating_score +
            SEARCH_WEIGHT * search_score +
            CART_WEIGHT * cart_score
        )

        score_breakdown = {
            "content": round(content_score, 4),
            "collaborative": round(collab_score, 4),
            "rating": round(rating_score, 4),
            "search": round(search_score, 4),
            "cart": round(cart_score, 4)
        }

        candidates.append((total_score, pid, product, score_breakdown))

    # ======================== PRIORITY QUEUE (HEAP) ========================
    # Use heapq.nlargest to get Top-N in O(N log K) time
    # This is more efficient than full sort O(N log N) when K << N
    #
    # heapq.nlargest uses a min-heap of size K internally:
    # - Maintains a heap of the K largest elements seen so far
    # - For each new element, if it's larger than heap minimum, replace
    # - Result: Top-K elements in O(N log K) time
    # ======================================================================

    top_recommendations = heapq.nlargest(top_n, candidates, key=lambda x: x[0])

    # Format results
    results = []
    for score, pid, product, breakdown in top_recommendations:
        results.append((product, round(score, 4), breakdown))

    return results


def _calculate_content_score(product: Product, user: User,
                              product_map: dict) -> float:
    """
    Calculate content-based score: average Jaccard similarity between
    the candidate product and all products the user has purchased.

    If user hasn't purchased anything, also check category match.

    Time Complexity: O(H * T) where H = purchase history size, T = tags per product
    """
    if not user.purchase_history:
        return 0.0

    total_similarity = 0.0
    count = 0

    for purchased_id in user.purchase_history:
        if purchased_id in product_map:
            sim = jaccard_similarity(product, product_map[purchased_id])
            total_similarity += sim
            count += 1

    if count == 0:
        return 0.0

    avg_sim = total_similarity / count

    # Bonus: if the product is in the same category as any purchase
    purchased_categories = set()
    for pid in user.purchase_history:
        if pid in product_map:
            purchased_categories.add(product_map[pid].category)

    if product.category in purchased_categories:
        avg_sim = min(1.0, avg_sim + 0.15)  # Category bonus, capped at 1.0

    return avg_sim


def _calculate_search_score(product: Product, user: User) -> float:
    """
    Calculate how well a product matches the user's search history.
    Checks if any search query terms appear in the product's tags or name.

    Time Complexity: O(S * T) where S = search terms, T = tags per product
    """
    if not user.search_history:
        return 0.0

    matches = 0
    product_text = product.name.lower() + " " + " ".join(product.tags)

    for query in user.search_history:
        query_words = query.lower().split()
        for word in query_words:
            if word in product_text:
                matches += 1
                break  # Count each query only once

    return matches / len(user.search_history)


def _calculate_cart_score(product: Product, user: User,
                           product_map: dict) -> float:
    """
    Calculate how similar a product is to items in the user's cart.
    Uses Jaccard Similarity averaged across all cart items.

    Time Complexity: O(C * T) where C = cart items, T = tags per product
    """
    if not user.cart:
        return 0.0

    total_similarity = 0.0
    count = 0

    for cart_pid in user.cart:
        if cart_pid in product_map:
            sim = jaccard_similarity(product, product_map[cart_pid])
            total_similarity += sim
            count += 1

    if count == 0:
        return 0.0

    return total_similarity / count


def get_category_recommendations(category: str, product_map: dict,
                                  category_map: dict,
                                  top_n: int = 5) -> list:
    """
    Get top recommended products within a specific category.
    Ranked by average rating (highest first).

    Algorithm:
    1. Look up category in category_map — O(1)
    2. Sort products by rating — O(K log K) where K = products in category
    3. Return top N

    Args:
        category: Category name to filter by
        product_map: {product_id: Product}
        category_map: {category: [Product, ...]}
        top_n: Number of recommendations

    Returns:
        list: [(Product, rating_score), ...] sorted by rating

    DSA: HashMap lookup + Sorting (TimSort)
    """
    if category not in category_map:
        return []

    products = category_map[category]

    # Sort by average rating (descending) — TimSort O(K log K)
    sorted_products = sorted(products, key=lambda p: p.avg_rating, reverse=True)

    results = [(p, p.avg_rating) for p in sorted_products[:top_n]]
    return results


def get_search_based_recommendations(user: User, product_map: dict,
                                      top_n: int = 5) -> list:
    """
    Generate recommendations based on the user's search history.
    Products whose tags/name match search queries are scored higher.

    Algorithm:
    1. For each product, calculate search match score
    2. Filter out already-interacted products
    3. Sort by search score
    4. Return top N

    DSA: String matching + HashMap + Sorting
    """
    interacted = user.get_all_interacted_products()
    candidates = []

    for pid, product in product_map.items():
        if pid in interacted:
            continue

        score = _calculate_search_score(product, user)
        if score > 0:
            candidates.append((product, round(score, 4)))

    # Sort by score descending
    candidates.sort(key=lambda x: x[1], reverse=True)
    return candidates[:top_n]


def get_cart_based_recommendations(user: User, product_map: dict,
                                    top_n: int = 5) -> list:
    """
    Recommend products similar to what's in the user's cart.
    "You might also like..." feature.

    Algorithm:
    1. For each cart item, find similar products (Jaccard)
    2. Aggregate scores for each candidate
    3. Filter out already-interacted products
    4. Use heap to get top N

    DSA: Jaccard Similarity + Score Aggregation + Priority Queue
    """
    interacted = user.get_all_interacted_products()
    candidate_scores = defaultdict(float)

    for cart_pid in user.cart:
        if cart_pid not in product_map:
            continue

        # Get similar products for this cart item
        similar = get_similar_products(cart_pid, product_map, top_n=10)

        for product, sim_score in similar:
            if product.id not in interacted:
                candidate_scores[product.id] += sim_score

    # Use heapq for top-N extraction — O(N log K)
    results = []
    for pid, score in candidate_scores.items():
        results.append((product_map[pid], round(score, 4)))

    top_results = heapq.nlargest(top_n, results, key=lambda x: x[1])
    return top_results
