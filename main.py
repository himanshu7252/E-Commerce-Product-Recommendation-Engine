# =============================================================================
# main.py — E-Commerce Product Recommendation Engine (CLI Entry Point)
# =============================================================================
# This is the main entry point for the application.
# It provides an interactive CLI menu for all recommendation features.
#
# Features:
#   1. View All Products
#   2. View All Users
#   3. Get Personalized Recommendations
#   4. Get Category-wise Recommendations
#   5. Get Similar Products
#   6. Search Products (Trie Autocomplete)
#   7. View User History (Purchases, Searches, Cart)
#   8. Generate Recommendation Report
#   9. Simulate Before/After Comparison
#   0. Exit
#
# Usage:
#   python main.py
# =============================================================================

import sys
import os
import io

# ===== Fix Windows console encoding for Unicode characters =====
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

# Ensure the project root is in the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tabulate import tabulate
from src.data_loader import (
    load_products, load_users, build_category_map, build_rating_map
)
from src.similarity import get_similar_products
from src.recommender import (
    get_personalized_recommendations,
    get_category_recommendations,
    get_search_based_recommendations,
    get_cart_based_recommendations
)
from src.trie import Trie
from src.report_generator import generate_report, generate_comparison_report


# ===================== ANSI COLOR CODES (for terminal styling) =====================
class Colors:
    HEADER = "\033[95m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    END = "\033[0m"


def print_banner():
    """Display the application banner."""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║     🛒  E-COMMERCE PRODUCT RECOMMENDATION ENGINE  🛒                ║
║                                                                      ║
║     DSA Course Project — Powered by Algorithms                       ║
║     HashMap • Sorting • Priority Queue • Trie • Jaccard Similarity   ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
{Colors.END}"""
    print(banner)


def print_menu():
    """Display the main menu."""
    menu = f"""
{Colors.YELLOW}{'─' * 60}{Colors.END}
{Colors.BOLD}  MAIN MENU{Colors.END}
{Colors.YELLOW}{'─' * 60}{Colors.END}
  {Colors.GREEN}[1]{Colors.END}  📦 View All Products
  {Colors.GREEN}[2]{Colors.END}  👤 View All Users
  {Colors.GREEN}[3]{Colors.END}  🎯 Get Personalized Recommendations
  {Colors.GREEN}[4]{Colors.END}  📂 Get Category-wise Recommendations
  {Colors.GREEN}[5]{Colors.END}  🔗 Get Similar Products
  {Colors.GREEN}[6]{Colors.END}  🔍 Search Products (Trie Autocomplete)
  {Colors.GREEN}[7]{Colors.END}  📋 View User History
  {Colors.GREEN}[8]{Colors.END}  📄 Generate Recommendation Report
  {Colors.GREEN}[9]{Colors.END}  🔄 Simulate Before/After Comparison
  {Colors.RED}[0]{Colors.END}  ❌ Exit
{Colors.YELLOW}{'─' * 60}{Colors.END}"""
    print(menu)


def view_all_products(product_map):
    """Display all products in a formatted table."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}📦 ALL PRODUCTS ({len(product_map)} items){Colors.END}\n")

    table_data = []
    for pid in sorted(product_map.keys()):
        p = product_map[pid]
        table_data.append([
            p.id, p.name, p.category,
            f"₹{p.price:,.2f}", f"⭐ {p.avg_rating}",
            ", ".join(sorted(list(p.tags))[:4]) + "..."
        ])

    headers = ["ID", "Name", "Category", "Price", "Rating", "Tags"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))


def view_all_users(user_map, product_map):
    """Display all users with their interaction summary."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}👤 ALL USERS ({len(user_map)} users){Colors.END}\n")

    table_data = []
    for uid in sorted(user_map.keys()):
        u = user_map[uid]
        table_data.append([
            u.id, u.name,
            len(u.purchase_history),
            len(u.search_history),
            len(u.cart),
            len(u.ratings)
        ])

    headers = ["ID", "Name", "Purchases", "Searches", "Cart", "Ratings"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))


def select_user(user_map):
    """Prompt user to select a user ID."""
    print(f"\n{Colors.YELLOW}Available Users:{Colors.END}")
    for uid in sorted(user_map.keys()):
        u = user_map[uid]
        print(f"  {Colors.GREEN}{uid}{Colors.END} — {u.name}")

    user_id = input(f"\n{Colors.BOLD}Enter User ID: {Colors.END}").strip().upper()

    if user_id not in user_map:
        print(f"{Colors.RED}❌ User '{user_id}' not found!{Colors.END}")
        return None

    return user_map[user_id]


def personalized_recommendations(product_map, user_map, rating_map):
    """Get and display personalized recommendations for a user."""
    user = select_user(user_map)
    if not user:
        return

    print(f"\n{Colors.BOLD}{Colors.CYAN}🎯 PERSONALIZED RECOMMENDATIONS for {user.name}{Colors.END}")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    recs = get_personalized_recommendations(user, product_map, user_map,
                                             rating_map, top_n=10)

    if not recs:
        print(f"{Colors.YELLOW}No recommendations available.{Colors.END}")
        return

    table_data = []
    for i, (product, score, breakdown) in enumerate(recs, 1):
        table_data.append([
            i, product.name, product.category,
            f"₹{product.price:,.2f}", f"⭐ {product.avg_rating}",
            f"{score:.4f}"
        ])

    headers = ["Rank", "Product", "Category", "Price", "Rating", "Score"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

    # Show score breakdown for top recommendation
    if recs:
        print(f"\n{Colors.BOLD}📊 Score Breakdown (Top Recommendation: {recs[0][0].name}):{Colors.END}")
        bd = recs[0][2]
        breakdown_data = [
            ["Content (Jaccard)", f"{bd['content']:.4f}", "35%"],
            ["Collaborative", f"{bd['collaborative']:.4f}", "25%"],
            ["Rating", f"{bd['rating']:.4f}", "20%"],
            ["Search Match", f"{bd['search']:.4f}", "10%"],
            ["Cart Similarity", f"{bd['cart']:.4f}", "10%"],
        ]
        print(tabulate(breakdown_data, headers=["Signal", "Score", "Weight"],
                       tablefmt="fancy_grid"))


def category_recommendations(product_map, category_map):
    """Get and display category-wise recommendations."""
    print(f"\n{Colors.YELLOW}Available Categories:{Colors.END}")
    categories = sorted(category_map.keys())
    for i, cat in enumerate(categories, 1):
        count = len(category_map[cat])
        print(f"  {Colors.GREEN}[{i}]{Colors.END} {cat} ({count} products)")

    choice = input(f"\n{Colors.BOLD}Enter category number: {Colors.END}").strip()

    try:
        idx = int(choice) - 1
        if 0 <= idx < len(categories):
            category = categories[idx]
        else:
            print(f"{Colors.RED}❌ Invalid choice!{Colors.END}")
            return
    except ValueError:
        print(f"{Colors.RED}❌ Please enter a number!{Colors.END}")
        return

    print(f"\n{Colors.BOLD}{Colors.CYAN}📂 TOP PRODUCTS in {category}{Colors.END}")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    recs = get_category_recommendations(category, product_map, category_map, top_n=5)

    table_data = []
    for i, (product, score) in enumerate(recs, 1):
        table_data.append([
            i, product.name, f"₹{product.price:,.2f}",
            f"⭐ {score}/5", ", ".join(sorted(list(product.tags))[:4])
        ])

    headers = ["Rank", "Product", "Price", "Rating", "Tags"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))


def similar_products(product_map):
    """Find and display similar products for a given product."""
    print(f"\n{Colors.YELLOW}Enter a Product ID (e.g., P001-P025):{Colors.END}")
    pid = input(f"{Colors.BOLD}Product ID: {Colors.END}").strip().upper()

    if pid not in product_map:
        print(f"{Colors.RED}❌ Product '{pid}' not found!{Colors.END}")
        return

    target = product_map[pid]
    print(f"\n{Colors.BOLD}{Colors.CYAN}🔗 PRODUCTS SIMILAR TO: {target.name}{Colors.END}")
    print(f"   Category: {target.category} | Tags: {', '.join(sorted(target.tags))}")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    similar = get_similar_products(pid, product_map, top_n=5)

    if not similar:
        print(f"{Colors.YELLOW}No similar products found.{Colors.END}")
        return

    table_data = []
    for i, (product, score) in enumerate(similar, 1):
        # Show which tags matched
        common_tags = target.tags & product.tags
        table_data.append([
            i, product.name, product.category,
            f"{score:.4f}", ", ".join(sorted(common_tags))
        ])

    headers = ["Rank", "Product", "Category", "Similarity", "Common Tags"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))


def search_products(trie, product_map):
    """Search products using Trie autocomplete."""
    print(f"\n{Colors.BOLD}{Colors.CYAN}🔍 PRODUCT SEARCH (Trie Autocomplete){Colors.END}")
    print(f"   Type a prefix to search (e.g., 'wire', 'lap', 'cot')")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    prefix = input(f"\n{Colors.BOLD}Search: {Colors.END}").strip()

    if not prefix:
        print(f"{Colors.RED}❌ Please enter a search term!{Colors.END}")
        return

    results = trie.autocomplete(prefix)

    if not results:
        print(f"{Colors.YELLOW}No products found matching '{prefix}'{Colors.END}")
        return

    print(f"\n{Colors.GREEN}Found {len(results)} matching product(s):{Colors.END}\n")

    table_data = []
    for name in results:
        # Find the product by name
        for p in product_map.values():
            if p.name == name:
                table_data.append([
                    p.id, p.name, p.category,
                    f"₹{p.price:,.2f}", f"⭐ {p.avg_rating}"
                ])
                break

    headers = ["ID", "Product Name", "Category", "Price", "Rating"]
    print(tabulate(table_data, headers=headers, tablefmt="fancy_grid"))


def view_user_history(user_map, product_map):
    """Display detailed user history."""
    user = select_user(user_map)
    if not user:
        return

    print(f"\n{Colors.BOLD}{Colors.CYAN}📋 HISTORY for {user.name} ({user.id}){Colors.END}")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    # Purchase History
    print(f"\n  {Colors.BOLD}📦 Purchase History:{Colors.END}")
    if user.purchase_history:
        for pid in user.purchase_history:
            if pid in product_map:
                p = product_map[pid]
                print(f"    • [{pid}] {p.name} — ₹{p.price:,.2f}")
            else:
                print(f"    • [{pid}] (Product not found)")
    else:
        print(f"    (No purchases)")

    # Search History
    print(f"\n  {Colors.BOLD}🔍 Search History:{Colors.END}")
    if user.search_history:
        for query in user.search_history:
            print(f"    • \"{query}\"")
    else:
        print(f"    (No searches)")

    # Cart
    print(f"\n  {Colors.BOLD}🛒 Cart Items:{Colors.END}")
    if user.cart:
        for pid in user.cart:
            if pid in product_map:
                p = product_map[pid]
                print(f"    • [{pid}] {p.name} — ₹{p.price:,.2f}")
            else:
                print(f"    • [{pid}] (Product not found)")
    else:
        print(f"    (Cart is empty)")

    # Ratings
    print(f"\n  {Colors.BOLD}⭐ Ratings Given:{Colors.END}")
    if user.ratings:
        for pid, rating in user.ratings.items():
            if pid in product_map:
                p = product_map[pid]
                stars = "★" * rating + "☆" * (5 - rating)
                print(f"    • [{pid}] {p.name} — {stars} ({rating}/5)")
            else:
                print(f"    • [{pid}] — {rating}/5")
    else:
        print(f"    (No ratings)")


def generate_full_report(product_map, user_map, rating_map, category_map):
    """Generate a comprehensive recommendation report for a user."""
    user = select_user(user_map)
    if not user:
        return

    print(f"\n{Colors.YELLOW}⏳ Generating recommendation report for {user.name}...{Colors.END}")

    # Get personalized recommendations
    personalized = get_personalized_recommendations(user, product_map, user_map,
                                                     rating_map, top_n=10)

    # Get category-wise recommendations
    cat_recs = {}
    for category in sorted(category_map.keys()):
        cat_recs[category] = get_category_recommendations(
            category, product_map, category_map, top_n=3
        )

    # Get similar product recommendations (for first 2 purchased products)
    similar_recs = {}
    for pid in user.purchase_history[:2]:
        if pid in product_map:
            product = product_map[pid]
            similar = get_similar_products(pid, product_map, top_n=3)
            similar_recs[product.name] = similar

    # Generate report
    filepath = generate_report(user, personalized, cat_recs, similar_recs)

    print(f"\n{Colors.GREEN}✅ Report generated successfully!{Colors.END}")
    print(f"   📄 Saved to: {Colors.BOLD}{filepath}{Colors.END}")


def simulate_comparison(product_map, user_map, rating_map):
    """
    Simulate before/after recommendation comparison.
    Shows how recommendations change when a user's activity changes.
    """
    user = select_user(user_map)
    if not user:
        return

    print(f"\n{Colors.BOLD}{Colors.CYAN}🔄 BEFORE/AFTER COMPARISON for {user.name}{Colors.END}")
    print(f"{Colors.YELLOW}{'─' * 60}{Colors.END}")

    # BEFORE: Current recommendations
    print(f"\n{Colors.BOLD}📊 BEFORE (Current Activity):{Colors.END}")
    before_recs = get_personalized_recommendations(user, product_map, user_map,
                                                    rating_map, top_n=5)
    if before_recs:
        table_data = []
        for i, (product, score, _) in enumerate(before_recs, 1):
            table_data.append([i, product.name, f"{score:.4f}"])
        print(tabulate(table_data, headers=["Rank", "Product", "Score"],
                       tablefmt="fancy_grid"))

    # Simulate new activity: add a search and a cart item
    print(f"\n{Colors.YELLOW}⚡ Simulating new user activity:{Colors.END}")
    print(f"   + Adding 'yoga fitness' to search history")
    print(f"   + Adding 'Yoga Mat Premium (P021)' to cart")

    # Save original state
    original_search = user.search_history.copy()
    original_cart = user.cart.copy()

    # Modify user activity
    user.search_history.append("yoga fitness")
    if "P021" not in user.cart:
        user.cart.append("P021")

    # AFTER: Updated recommendations
    print(f"\n{Colors.BOLD}📊 AFTER (Updated Activity):{Colors.END}")
    after_recs = get_personalized_recommendations(user, product_map, user_map,
                                                   rating_map, top_n=5)
    if after_recs:
        table_data = []
        for i, (product, score, _) in enumerate(after_recs, 1):
            table_data.append([i, product.name, f"{score:.4f}"])
        print(tabulate(table_data, headers=["Rank", "Product", "Score"],
                       tablefmt="fancy_grid"))

    # Generate comparison report
    filepath = generate_comparison_report(user, before_recs, after_recs)
    print(f"\n{Colors.GREEN}✅ Comparison report saved to: {filepath}{Colors.END}")

    # Restore original state
    user.search_history = original_search
    user.cart = original_cart


def main():
    """Main application entry point."""
    print_banner()

    # ===== PHASE 1: Load data into HashMaps =====
    print(f"{Colors.YELLOW}⏳ Loading data...{Colors.END}")

    product_map = load_products()
    user_map = load_users()
    category_map = build_category_map(product_map)
    rating_map = build_rating_map(user_map)

    print(f"{Colors.GREEN}✅ Loaded {len(product_map)} products, {len(user_map)} users, "
          f"{len(category_map)} categories{Colors.END}")

    # ===== PHASE 2: Build Trie for search autocomplete =====
    search_trie = Trie()
    for product in product_map.values():
        search_trie.insert(product.name)

    print(f"{Colors.GREEN}✅ Trie built with {len(product_map)} product names{Colors.END}")

    # ===== PHASE 3: Interactive Menu Loop =====
    while True:
        print_menu()
        choice = input(f"{Colors.BOLD}  Enter your choice [0-9]: {Colors.END}").strip()

        if choice == "1":
            view_all_products(product_map)
        elif choice == "2":
            view_all_users(user_map, product_map)
        elif choice == "3":
            personalized_recommendations(product_map, user_map, rating_map)
        elif choice == "4":
            category_recommendations(product_map, category_map)
        elif choice == "5":
            similar_products(product_map)
        elif choice == "6":
            search_products(search_trie, product_map)
        elif choice == "7":
            view_user_history(user_map, product_map)
        elif choice == "8":
            generate_full_report(product_map, user_map, rating_map, category_map)
        elif choice == "9":
            simulate_comparison(product_map, user_map, rating_map)
        elif choice == "0":
            print(f"\n{Colors.CYAN}👋 Thank you for using the Recommendation Engine!{Colors.END}")
            print(f"{Colors.CYAN}   Made with ❤️ as a DSA Course Project{Colors.END}\n")
            break
        else:
            print(f"{Colors.RED}❌ Invalid choice! Please enter 0-9.{Colors.END}")

        input(f"\n{Colors.YELLOW}Press Enter to continue...{Colors.END}")


if __name__ == "__main__":
    main()
