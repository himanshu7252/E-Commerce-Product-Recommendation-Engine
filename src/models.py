# =============================================================================
# models.py — Product & User Data Models
# =============================================================================
# This module defines the core data structures used throughout the project.
# - Product: represents an e-commerce product with category, tags, price, etc.
# - User: represents a customer with purchase history, search history, cart, ratings.
#
# DSA Concepts:
#   - Classes as structured data containers
#   - Sets for efficient tag operations (intersection, union → Jaccard Similarity)
#   - Dictionaries for O(1) rating lookups
# =============================================================================


class Product:
    """
    Represents a single product in the e-commerce catalog.

    Attributes:
        id       (str)   : Unique product identifier (e.g., "P001")
        name     (str)   : Product display name
        category (str)   : Product category (Electronics, Clothing, etc.)
        price    (float) : Product price in INR
        tags     (set)   : Set of descriptive tags (used for Jaccard Similarity)
        avg_rating (float): Average customer rating (1.0 - 5.0)
    """

    def __init__(self, id: str, name: str, category: str, price: float,
                 tags: list, avg_rating: float):
        self.id = id
        self.name = name
        self.category = category
        self.price = price
        # Store tags as a SET for O(1) intersection/union operations
        # This is critical for Jaccard Similarity calculation
        self.tags = set(tags)
        self.avg_rating = avg_rating

    def __repr__(self):
        return f"Product({self.id}, {self.name}, ₹{self.price})"

    def to_dict(self) -> dict:
        """Convert Product to dictionary for display/reporting."""
        return {
            "ID": self.id,
            "Name": self.name,
            "Category": self.category,
            "Price": f"₹{self.price:,.2f}",
            "Rating": f"{self.avg_rating}/5",
            "Tags": ", ".join(sorted(self.tags))
        }


class User:
    """
    Represents a customer/user with their interaction history.

    Attributes:
        id               (str)  : Unique user identifier (e.g., "U001")
        name             (str)  : User display name
        purchase_history (list) : List of product IDs the user has purchased
        search_history   (list) : List of search query strings
        cart             (list) : List of product IDs currently in cart
        ratings          (dict) : {product_id: rating} — user's ratings for products
    """

    def __init__(self, id: str, name: str, purchase_history: list,
                 search_history: list, cart: list, ratings: dict):
        self.id = id
        self.name = name
        # Lists preserve order (chronological purchase/search sequence)
        self.purchase_history = purchase_history
        self.search_history = search_history
        self.cart = cart
        # Dictionary for O(1) rating lookup by product ID
        self.ratings = ratings

    def __repr__(self):
        return f"User({self.id}, {self.name})"

    def get_all_interacted_products(self) -> set:
        """
        Returns a SET of all product IDs the user has interacted with.
        This includes purchased, carted, and rated products.
        Used to filter out already-known products from recommendations.

        DSA: Set operations for deduplication — O(n) construction, O(1) lookup.
        """
        interacted = set(self.purchase_history)
        interacted.update(self.cart)
        interacted.update(self.ratings.keys())
        return interacted

    def to_dict(self) -> dict:
        """Convert User to dictionary for display/reporting."""
        return {
            "ID": self.id,
            "Name": self.name,
            "Purchases": len(self.purchase_history),
            "Searches": len(self.search_history),
            "Cart Items": len(self.cart),
            "Ratings Given": len(self.ratings)
        }
