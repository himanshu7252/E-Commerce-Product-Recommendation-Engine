# =============================================================================
# trie.py — Trie (Prefix Tree) for Product Search Autocomplete
# =============================================================================
# This module implements a Trie data structure used for autocomplete
# functionality when users search for products by typing a prefix.
#
# DSA Concepts:
#   - Trie (Prefix Tree): Each node stores a character, children are next chars
#   - Time Complexity: O(L) for insert and search, where L = word length
#   - Space Complexity: O(ALPHABET_SIZE * L * N) where N = number of words
#
# Real-world Usage:
#   - Google Search autocomplete
#   - Amazon product search suggestions
#   - IDE code completion
# =============================================================================


class TrieNode:
    """
    A single node in the Trie.

    Attributes:
        children (dict) : Maps character → child TrieNode
        is_end   (bool) : True if this node marks the end of a complete word
        word     (str)  : The complete word stored at this node (only if is_end)
    """

    def __init__(self):
        # HashMap of children: char → TrieNode
        # Using dict gives O(1) child lookup
        self.children = {}
        self.is_end = False
        self.word = ""


class Trie:
    """
    Trie (Prefix Tree) for efficient prefix-based product name search.

    Operations:
        insert(word)          : Insert a word into the Trie — O(L)
        search(word)          : Check if exact word exists — O(L)
        starts_with(prefix)   : Check if any word starts with prefix — O(L)
        autocomplete(prefix)  : Get all words starting with prefix — O(L + K)
                                where K = number of matching words

    Example:
        trie = Trie()
        trie.insert("wireless bluetooth headphones")
        trie.insert("wireless mouse")
        results = trie.autocomplete("wire")
        # Returns: ["wireless bluetooth headphones", "wireless mouse"]
    """

    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        """
        Insert a word into the Trie.

        Algorithm:
        1. Start at root node
        2. For each character in the word (lowercased):
           - If character not in children, create new TrieNode
           - Move to the child node
        3. Mark the last node as end-of-word

        Time Complexity: O(L) where L = length of word
        """
        node = self.root
        word_lower = word.lower()

        for char in word_lower:
            # If this character path doesn't exist, create it
            if char not in node.children:
                node.children[char] = TrieNode()
            # Move down the trie
            node = node.children[char]

        # Mark end of word and store the original word
        node.is_end = True
        node.word = word  # Store original (not lowered) for display

    def search(self, word: str) -> bool:
        """
        Check if an exact word exists in the Trie.

        Time Complexity: O(L)
        """
        node = self._find_node(word.lower())
        return node is not None and node.is_end

    def starts_with(self, prefix: str) -> bool:
        """
        Check if any word in the Trie starts with the given prefix.

        Time Complexity: O(L) where L = length of prefix
        """
        return self._find_node(prefix.lower()) is not None

    def autocomplete(self, prefix: str) -> list:
        """
        Return all words in the Trie that start with the given prefix.

        Algorithm:
        1. Navigate to the node at end of prefix
        2. From that node, do DFS to find all end-of-word nodes
        3. Collect and return all complete words

        Time Complexity: O(L + K) where L = prefix length, K = matching words
        """
        node = self._find_node(prefix.lower())
        if node is None:
            return []

        # Collect all words from this node downward using DFS
        results = []
        self._dfs_collect(node, results)
        return results

    def _find_node(self, prefix: str) -> TrieNode:
        """
        Navigate the Trie following the prefix characters.
        Returns the node at the end of the prefix, or None if prefix not found.
        """
        node = self.root
        for char in prefix:
            if char not in node.children:
                return None
            node = node.children[char]
        return node

    def _dfs_collect(self, node: TrieNode, results: list) -> None:
        """
        DFS traversal from a node to collect all complete words below it.
        This is the core of the autocomplete feature.

        DSA: Depth-First Search on a tree structure.
        """
        # If this node marks end of a word, add it to results
        if node.is_end:
            results.append(node.word)

        # Recursively visit all children (DFS)
        for char in sorted(node.children.keys()):
            self._dfs_collect(node.children[char], results)
