# =============================================================================
# similarity.py — Product Similarity Algorithms
# =============================================================================
# This module implements similarity calculation between products using:
# 1. Jaccard Similarity  — Content-based (using product tags)
# 2. Collaborative Score — Based on co-purchase patterns between users
#
# DSA Concepts:
#   - Set Operations: intersection (∩), union (∪) for Jaccard
#   - HashMap traversal for collaborative filtering
#   - Time/Space complexity analysis
#
# Real-world parallel:
#   - Amazon: "Customers who bought this also bought..."
#   - Myntra: "Similar styles"
#   - Netflix: "Because you watched..."
# =============================================================================

from src.models import Product, User


def jaccard_similarity(product_a: Product, product_b: Product) -> float:
    """
    Calculate Jaccard Similarity between two products based on their tags.

    Formula:
        J(A, B) = |A ∩ B| / |A ∪ B|

    Where A and B are the tag sets of two products.

    Returns:
        float: Similarity score between 0.0 (no overlap) and 1.0 (identical tags)

    DSA:
        - Set intersection: O(min(|A|, |B|))
        - Set union: O(|A| + |B|)
        - Overall: O(|A| + |B|)

    Example:
        Product A tags: {wireless, bluetooth, audio, headphones}
        Product B tags: {wireless, bluetooth, mouse, ergonomic}
        Intersection: {wireless, bluetooth} → size 2
        Union: {wireless, bluetooth, audio, headphones, mouse, ergonomic} → size 6
        Jaccard = 2/6 = 0.333
    """
    # Get tag sets (already stored as sets in Product class)
    tags_a = product_a.tags
    tags_b = product_b.tags

    # Handle edge case: both products have no tags
    if len(tags_a) == 0 and len(tags_b) == 0:
        return 0.0

    # Set intersection: elements common to both — O(min(|A|, |B|))
    intersection = tags_a & tags_b  # Python set intersection operator

    # Set union: all unique elements from both — O(|A| + |B|)
    union = tags_a | tags_b  # Python set union operator

    # Jaccard formula: |intersection| / |union|
    # Guard against division by zero (shouldn't happen if union > 0)
    if len(union) == 0:
        return 0.0

    similarity = len(intersection) / len(union)
    return round(similarity, 4)


def get_similar_products(product_id: str, product_map: dict, top_n: int = 5) -> list:
    """
    Find the top N most similar products to a given product.

    Algorithm:
    1. Get the target product
    2. Calculate Jaccard Similarity with every other product
    3. Sort by similarity score (descending)
    4. Return top N results

    Args:
        product_id: ID of the product to find similar items for
        product_map: {product_id: Product} HashMap
        top_n: Number of similar products to return

    Returns:
        list: [(Product, similarity_score), ...] sorted by score descending

    Time Complexity: O(P * T + P log P)
        where P = number of products, T = avg tags per product
        - O(P * T) for calculating all similarities
        - O(P log P) for sorting

    DSA: HashMap traversal + Sorting (TimSort)
    """
    if product_id not in product_map:
        return []

    target_product = product_map[product_id]
    similarities = []

    # Compare target with every other product — O(P * T)
    for pid, product in product_map.items():
        if pid == product_id:
            continue  # Skip comparing with itself

        score = jaccard_similarity(target_product, product)
        if score > 0:  # Only include products with some similarity
            similarities.append((product, score))

    # Sort by similarity score in descending order — O(P log P) TimSort
    similarities.sort(key=lambda x: x[1], reverse=True)

    # Return top N
    return similarities[:top_n]


def collaborative_score(user: User, other_user: User) -> float:
    """
    Calculate a collaborative similarity score between two users.
    Based on how many products they have co-purchased.

    Formula:
        score = |purchases_A ∩ purchases_B| / |purchases_A ∪ purchases_B|

    This is essentially Jaccard Similarity on user purchase histories.

    Args:
        user: The target user
        other_user: Another user to compare with

    Returns:
        float: Score between 0.0 and 1.0

    DSA: Set operations on lists → O(N) conversion to set, O(min) intersection
    """
    # Convert purchase histories to sets for set operations
    set_a = set(user.purchase_history)
    set_b = set(other_user.purchase_history)

    if len(set_a) == 0 and len(set_b) == 0:
        return 0.0

    intersection = set_a & set_b
    union = set_a | set_b

    if len(union) == 0:
        return 0.0

    return round(len(intersection) / len(union), 4)


def get_collaborative_recommendations(user: User, user_map: dict,
                                       product_map: dict, top_n: int = 5) -> list:
    """
    Generate recommendations based on collaborative filtering.

    Algorithm:
    1. Find similar users (by co-purchase overlap)
    2. Collect products that similar users bought but target user hasn't
    3. Score each candidate product by how many similar users bought it
    4. Sort and return top N

    This is a simplified User-Based Collaborative Filtering approach.

    Args:
        user: Target user to generate recommendations for
        user_map: {user_id: User} HashMap
        product_map: {product_id: Product} HashMap
        top_n: Number of recommendations

    Returns:
        list: [(Product, score), ...] sorted by score descending

    DSA: HashMap traversal + Set difference + Counter/frequency map + Sorting
    """
    user_purchases = set(user.purchase_history)
    user_interacted = user.get_all_interacted_products()

    # Step 1: Find similar users and their similarity scores
    similar_users = []
    for uid, other in user_map.items():
        if uid == user.id:
            continue
        score = collaborative_score(user, other)
        if score > 0:
            similar_users.append((other, score))

    # Step 2: Collect candidate products from similar users
    # candidate_scores: {product_id: aggregated_score}
    candidate_scores = {}

    for other_user, sim_score in similar_users:
        # Products the similar user bought that our user hasn't interacted with
        new_products = set(other_user.purchase_history) - user_interacted

        for pid in new_products:
            if pid in product_map:
                # Weight by user similarity score
                if pid not in candidate_scores:
                    candidate_scores[pid] = 0.0
                candidate_scores[pid] += sim_score

    # Step 3: Sort candidates by score
    results = []
    for pid, score in candidate_scores.items():
        results.append((product_map[pid], round(score, 4)))

    results.sort(key=lambda x: x[1], reverse=True)

    return results[:top_n]
