# =============================================================================
# report_generator.py — Recommendation Report Generator
# =============================================================================
# This module generates text-based recommendation reports and saves them
# to the outputs/ directory. Reports include user profile, recommendations,
# score breakdowns, and timestamps.
#
# DSA Concepts:
#   - String formatting and aggregation
#   - File I/O operations
#   - Data serialization
# =============================================================================

import os
from datetime import datetime


def generate_report(user, personalized_recs: list, category_recs: dict,
                    similar_product_recs: dict, output_dir: str = None) -> str:
    """
    Generate a comprehensive recommendation report for a user.

    Args:
        user: User object
        personalized_recs: [(Product, score, breakdown), ...]
        category_recs: {category: [(Product, score), ...]}
        similar_product_recs: {product_name: [(Product, score), ...]}
        output_dir: Directory to save the report

    Returns:
        str: Path to the generated report file
    """
    if output_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(base_dir, "outputs")

    # Create outputs directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"recommendation_report_{user.id}_{timestamp}.txt"
    filepath = os.path.join(output_dir, filename)

    lines = []

    # ===== HEADER =====
    lines.append("=" * 72)
    lines.append("   E-COMMERCE PRODUCT RECOMMENDATION ENGINE — REPORT")
    lines.append("=" * 72)
    lines.append(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"   Engine Version: 1.0.0")
    lines.append("=" * 72)
    lines.append("")

    # ===== USER PROFILE =====
    lines.append("┌" + "─" * 70 + "┐")
    lines.append("│  USER PROFILE" + " " * 56 + "│")
    lines.append("├" + "─" * 70 + "┤")
    lines.append(f"│  ID:       {user.id:<59}│")
    lines.append(f"│  Name:     {user.name:<59}│")
    lines.append(f"│  Purchases: {len(user.purchase_history):<58}│")
    lines.append(f"│  Searches:  {len(user.search_history):<58}│")
    lines.append(f"│  Cart:      {len(user.cart):<58}│")
    lines.append(f"│  Ratings:   {len(user.ratings):<58}│")
    lines.append("└" + "─" * 70 + "┘")
    lines.append("")

    # ===== PURCHASE HISTORY =====
    lines.append("  📦 Purchase History: " + ", ".join(user.purchase_history))
    lines.append("  🔍 Search History:   " + ", ".join(user.search_history))
    lines.append("  🛒 Cart Items:       " + ", ".join(user.cart))
    lines.append("")

    # ===== PERSONALIZED RECOMMENDATIONS =====
    lines.append("─" * 72)
    lines.append("  🎯 PERSONALIZED RECOMMENDATIONS (Top-N)")
    lines.append("─" * 72)

    if personalized_recs:
        lines.append(f"  {'Rank':<6}{'Product':<35}{'Score':<10}{'Category':<15}")
        lines.append(f"  {'─'*5:<6}{'─'*33:<35}{'─'*8:<10}{'─'*13:<15}")

        for i, (product, score, breakdown) in enumerate(personalized_recs, 1):
            name = product.name[:33]
            lines.append(f"  {i:<6}{name:<35}{score:<10.4f}{product.category:<15}")

        lines.append("")
        lines.append("  Score Breakdown (first recommendation):")
        if personalized_recs:
            bd = personalized_recs[0][2]
            lines.append(f"    Content:       {bd['content']:.4f}  (weight: {0.35})")
            lines.append(f"    Collaborative: {bd['collaborative']:.4f}  (weight: {0.25})")
            lines.append(f"    Rating:        {bd['rating']:.4f}  (weight: {0.20})")
            lines.append(f"    Search:        {bd['search']:.4f}  (weight: {0.10})")
            lines.append(f"    Cart:          {bd['cart']:.4f}  (weight: {0.10})")
    else:
        lines.append("  No personalized recommendations available.")
    lines.append("")

    # ===== CATEGORY-WISE RECOMMENDATIONS =====
    lines.append("─" * 72)
    lines.append("  📂 CATEGORY-WISE RECOMMENDATIONS")
    lines.append("─" * 72)

    for category, recs in category_recs.items():
        lines.append(f"\n  [{category}]")
        for i, (product, score) in enumerate(recs, 1):
            lines.append(f"    {i}. {product.name} (Rating: {score}/5)")
    lines.append("")

    # ===== SIMILAR PRODUCTS =====
    lines.append("─" * 72)
    lines.append("  🔗 SIMILAR PRODUCT RECOMMENDATIONS")
    lines.append("─" * 72)

    for product_name, recs in similar_product_recs.items():
        lines.append(f"\n  Products similar to \"{product_name}\":")
        for i, (product, score) in enumerate(recs, 1):
            lines.append(f"    {i}. {product.name} (Similarity: {score:.4f})")
    lines.append("")

    # ===== DSA CONCEPTS SUMMARY =====
    lines.append("─" * 72)
    lines.append("  📊 DSA CONCEPTS USED IN THIS REPORT")
    lines.append("─" * 72)
    lines.append("  • HashMap (dict)     → O(1) product/user lookups")
    lines.append("  • Jaccard Similarity → Set intersection/union on tags")
    lines.append("  • Priority Queue     → heapq.nlargest for Top-N extraction")
    lines.append("  • Sorting (TimSort)  → O(N log N) ranking by score")
    lines.append("  • Trie               → Prefix-based product search")
    lines.append("  • Collaborative      → User similarity via co-purchases")
    lines.append("")

    # ===== FOOTER =====
    lines.append("=" * 72)
    lines.append("   END OF REPORT")
    lines.append("=" * 72)

    # Write to file
    report_content = "\n".join(lines)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_content)

    return filepath


def generate_comparison_report(user, before_recs: list, after_recs: list,
                                output_dir: str = None) -> str:
    """
    Generate a before/after comparison report showing how recommendations
    change based on user activity.

    Args:
        user: User object
        before_recs: Recommendations before new activity
        after_recs: Recommendations after new activity
        output_dir: Output directory

    Returns:
        str: Path to the generated report file
    """
    if output_dir is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        output_dir = os.path.join(base_dir, "outputs")

    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"comparison_report_{user.id}_{timestamp}.txt"
    filepath = os.path.join(output_dir, filename)

    lines = []
    lines.append("=" * 72)
    lines.append("   RECOMMENDATION COMPARISON REPORT — BEFORE vs AFTER")
    lines.append("=" * 72)
    lines.append(f"   User: {user.name} ({user.id})")
    lines.append(f"   Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 72)
    lines.append("")

    lines.append("  BEFORE (Original Recommendations):")
    lines.append("  " + "─" * 50)
    for i, (product, score, _) in enumerate(before_recs[:5], 1):
        lines.append(f"    {i}. {product.name} (Score: {score:.4f})")

    lines.append("")
    lines.append("  AFTER (Updated Recommendations):")
    lines.append("  " + "─" * 50)
    for i, (product, score, _) in enumerate(after_recs[:5], 1):
        lines.append(f"    {i}. {product.name} (Score: {score:.4f})")

    lines.append("")
    lines.append("=" * 72)

    report_content = "\n".join(lines)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(report_content)

    return filepath
