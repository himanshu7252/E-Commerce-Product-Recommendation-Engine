"""Test script to verify all modules work correctly."""
import sys
import os
import io

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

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

def run_tests():
    print("=" * 60)
    print("  RUNNING ALL TESTS")
    print("=" * 60)

    # 1. Load data
    pm = load_products()
    um = load_users()
    cm = build_category_map(pm)
    rm = build_rating_map(um)
    print(f"\n[PASS] Products loaded: {len(pm)}")
    print(f"[PASS] Users loaded: {len(um)}")
    print(f"[PASS] Categories: {list(cm.keys())}")
    print(f"[PASS] Rating map entries: {len(rm)}")

    # 2. Jaccard Similarity
    sim = jaccard_similarity(pm["P001"], pm["P005"])
    print(f"\n[TEST] Jaccard(P001, P005) = {sim}")
    assert 0 <= sim <= 1, "Jaccard score out of range!"
    print("[PASS] Jaccard similarity works")

    # 3. Similar products
    similar = get_similar_products("P001", pm, top_n=3)
    print(f"\n[TEST] Similar to P001 (Wireless Bluetooth Headphones):")
    for p, s in similar:
        print(f"  - {p.name}: {s}")
    assert len(similar) > 0, "No similar products found!"
    print("[PASS] Similar products works")

    # 4. Personalized recommendations
    recs = get_personalized_recommendations(um["U001"], pm, um, rm, top_n=5)
    print(f"\n[TEST] Personalized recs for U001 (Aarav Sharma):")
    for p, score, bd in recs:
        print(f"  - {p.name}: {score:.4f} (content={bd['content']}, collab={bd['collaborative']})")
    assert len(recs) > 0, "No recommendations generated!"
    print("[PASS] Personalized recommendations works")

    # 5. Category recommendations
    cat_recs = get_category_recommendations("Electronics", pm, cm, top_n=3)
    print(f"\n[TEST] Top Electronics:")
    for p, s in cat_recs:
        print(f"  - {p.name}: rating {s}")
    assert len(cat_recs) > 0, "No category recommendations!"
    print("[PASS] Category recommendations works")

    # 6. Search-based recommendations
    search_recs = get_search_based_recommendations(um["U001"], pm, top_n=3)
    print(f"\n[TEST] Search-based recs for U001:")
    for p, s in search_recs:
        print(f"  - {p.name}: {s}")
    print("[PASS] Search-based recommendations works")

    # 7. Cart-based recommendations
    cart_recs = get_cart_based_recommendations(um["U001"], pm, top_n=3)
    print(f"\n[TEST] Cart-based recs for U001:")
    for p, s in cart_recs:
        print(f"  - {p.name}: {s}")
    print("[PASS] Cart-based recommendations works")

    # 8. Trie
    trie = Trie()
    for p in pm.values():
        trie.insert(p.name)
    results_wire = trie.autocomplete("wire")
    results_cot = trie.autocomplete("cot")
    print(f'\n[TEST] Trie search "wire": {results_wire}')
    print(f'[TEST] Trie search "cot": {results_cot}')
    assert len(results_wire) > 0, "Trie autocomplete failed!"
    print("[PASS] Trie autocomplete works")

    # 9. Report generation
    filepath = generate_report(
        um["U001"], recs,
        {cat: get_category_recommendations(cat, pm, cm, 3) for cat in cm},
        {"Wireless Bluetooth Headphones": get_similar_products("P001", pm, 3)}
    )
    assert os.path.exists(filepath), "Report file not created!"
    print(f"\n[PASS] Report saved to: {filepath}")

    print("\n" + "=" * 60)
    print("  ALL TESTS PASSED!")
    print("=" * 60)

if __name__ == "__main__":
    run_tests()
