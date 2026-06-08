// =============================================================================
// script.js — Frontend Logic for the Recommendation Engine
// =============================================================================

// ===== GLOBAL DATA CACHE =====
let allProducts = [];
let allUsers = [];
let stats = {};

// ===== INITIALIZATION =====
document.addEventListener("DOMContentLoaded", async () => {
    await loadDashboard();
    await loadProducts();
    await loadUsers();
    populateSelects();
});

// ===== SECTION NAVIGATION =====
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
    // Show selected
    document.getElementById("section-" + sectionId).classList.add("active");

    // Update nav links
    document.querySelectorAll(".nav-link").forEach(l => l.classList.remove("active"));
    document.querySelector(`.nav-link[data-section="${sectionId}"]`).classList.add("active");
}

// ===== DASHBOARD =====
async function loadDashboard() {
    try {
        const res = await fetch("/api/stats");
        stats = await res.json();

        const grid = document.getElementById("stats-grid");
        grid.innerHTML = `
            <div class="stat-card">
                <div class="stat-icon">📦</div>
                <div class="stat-value">${stats.total_products}</div>
                <div class="stat-label">Products</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">👤</div>
                <div class="stat-value">${stats.total_users}</div>
                <div class="stat-label">Users</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">📂</div>
                <div class="stat-value">${stats.total_categories}</div>
                <div class="stat-label">Categories</div>
            </div>
            <div class="stat-card">
                <div class="stat-icon">🧠</div>
                <div class="stat-value">${stats.dsa_concepts.length}</div>
                <div class="stat-label">DSA Concepts</div>
            </div>
        `;

        // DSA Concepts section
        const dsaGrid = document.getElementById("dsa-grid");
        const complexities = {
            "HashMap": "O(1) avg",
            "Jaccard Similarity": "O(|A|+|B|)",
            "Priority Queue": "O(N log K)",
            "Trie": "O(L) lookup",
            "Sorting (TimSort)": "O(N log N)",
            "Collaborative Filtering": "O(U × P)"
        };
        const descriptions = {
            "HashMap": "Python's dict provides constant-time average lookups. We store product_map {id→Product} and user_map {id→User} for instant data access, similar to database indexing.",
            "Jaccard Similarity": "Measures overlap between two sets: J(A,B) = |A∩B| / |A∪B|. We compute this on product tag sets to find similar products. Values range from 0 (no overlap) to 1 (identical).",
            "Priority Queue": "Using heapq.nlargest(K, N), we extract the top-K recommendations in O(N log K) time — more efficient than sorting all N candidates when K << N.",
            "Trie": "A prefix tree that stores product names character by character. Enables autocomplete search in O(L) time where L is the prefix length. Each node has a dict of children.",
            "Sorting (TimSort)": "Python's built-in sort uses TimSort (hybrid merge+insertion sort). We use it to rank candidate products by their weighted recommendation score.",
            "Collaborative Filtering": "Finds users with similar purchase histories and recommends products they bought that the target user hasn't seen. Uses Jaccard Similarity on purchase sets."
        };

        dsaGrid.innerHTML = stats.dsa_concepts.map(dsa => `
            <div class="dsa-card">
                <div class="dsa-icon">${dsa.icon}</div>
                <div class="dsa-name">${dsa.name}</div>
                <div class="dsa-usage">${descriptions[dsa.name] || dsa.usage}</div>
                <div class="dsa-complexity">${complexities[dsa.name] || ""}</div>
            </div>
        `).join("");

    } catch (err) {
        console.error("Failed to load dashboard:", err);
    }
}

// ===== PRODUCTS =====
async function loadProducts() {
    try {
        const res = await fetch("/api/products");
        allProducts = await res.json();
        renderProducts(allProducts);

        // Populate category filter
        const categories = [...new Set(allProducts.map(p => p.category))].sort();
        const filter = document.getElementById("category-filter");
        categories.forEach(cat => {
            const opt = document.createElement("option");
            opt.value = cat;
            opt.textContent = cat;
            filter.appendChild(opt);
        });
    } catch (err) {
        console.error("Failed to load products:", err);
    }
}

function renderProducts(products) {
    const grid = document.getElementById("products-grid");
    grid.innerHTML = products.map(p => `
        <div class="product-card">
            <div class="product-top">
                <span class="product-category cat-${getCategoryClass(p.category)}">${p.category}</span>
                <span class="product-id">${p.id}</span>
            </div>
            <div class="product-name">${p.name}</div>
            <div class="product-price">₹${p.price.toLocaleString("en-IN", {minimumFractionDigits: 2})}</div>
            <div class="product-rating">
                ${"★".repeat(Math.round(p.avg_rating))}${"☆".repeat(5 - Math.round(p.avg_rating))}
                <span style="color: var(--text-secondary)">${p.avg_rating}/5</span>
            </div>
            <div class="product-tags">
                ${p.tags.slice(0, 5).map(t => `<span class="tag">${t}</span>`).join("")}
                ${p.tags.length > 5 ? `<span class="tag">+${p.tags.length - 5}</span>` : ""}
            </div>
        </div>
    `).join("");
}

function getCategoryClass(category) {
    const map = {
        "Electronics": "electronics",
        "Clothing": "clothing",
        "Books": "books",
        "Home & Kitchen": "home",
        "Sports": "sports"
    };
    return map[category] || "electronics";
}

function filterProducts() {
    const cat = document.getElementById("category-filter").value;
    const filtered = cat === "all" ? allProducts : allProducts.filter(p => p.category === cat);
    renderProducts(filtered);
}

// ===== USERS =====
async function loadUsers() {
    try {
        const res = await fetch("/api/users");
        allUsers = await res.json();
        renderUsers(allUsers);
    } catch (err) {
        console.error("Failed to load users:", err);
    }
}

function renderUsers(users) {
    const grid = document.getElementById("users-grid");
    grid.innerHTML = users.map(u => `
        <div class="user-card" onclick="loadUserDetail('${u.id}', this)">
            <div class="user-avatar">${u.name.charAt(0)}</div>
            <div class="user-name">${u.name}</div>
            <div class="user-id-text">${u.id}</div>
            <div class="user-stats">
                <div class="user-stat"><span>📦</span> ${u.purchases} purchases</div>
                <div class="user-stat"><span>🔍</span> ${u.searches} searches</div>
                <div class="user-stat"><span>🛒</span> ${u.cart_items} in cart</div>
                <div class="user-stat"><span>⭐</span> ${u.ratings_given} ratings</div>
            </div>
        </div>
    `).join("");
}

async function loadUserDetail(userId, cardEl) {
    // Highlight selected card
    document.querySelectorAll(".user-card").forEach(c => c.classList.remove("selected"));
    if (cardEl) cardEl.classList.add("selected");

    try {
        const res = await fetch(`/api/user/${userId}`);
        const user = await res.json();

        const panel = document.getElementById("user-detail-panel");
        panel.classList.remove("hidden");

        panel.innerHTML = `
            <div class="detail-section">
                <h4>📦 Purchase History (${user.purchase_history.length} items)</h4>
                ${user.purchase_history.map(p => `
                    <div class="detail-item">
                        <span>${p.id}</span>
                        <span class="detail-item-name">${p.name}</span>
                        <span class="detail-item-meta">${p.category} · ₹${p.price.toLocaleString("en-IN")}</span>
                    </div>
                `).join("")}
            </div>
            <div class="detail-section">
                <h4>🔍 Search History</h4>
                <div style="display:flex;flex-wrap:wrap;gap:8px;">
                    ${user.search_history.map(q => `<span class="tag" style="padding:6px 12px;font-size:13px;">"${q}"</span>`).join("")}
                </div>
            </div>
            <div class="detail-section">
                <h4>🛒 Cart Items (${user.cart.length} items)</h4>
                ${user.cart.map(p => `
                    <div class="detail-item">
                        <span>${p.id}</span>
                        <span class="detail-item-name">${p.name}</span>
                        <span class="detail-item-meta">₹${p.price.toLocaleString("en-IN")}</span>
                    </div>
                `).join("")}
            </div>
            <div class="detail-section">
                <h4>⭐ Ratings Given</h4>
                ${user.ratings.map(r => `
                    <div class="detail-item">
                        <span>${r.id}</span>
                        <span class="detail-item-name">${r.name}</span>
                        <span class="detail-item-meta">${"★".repeat(r.rating)}${"☆".repeat(5 - r.rating)} (${r.rating}/5)</span>
                    </div>
                `).join("")}
            </div>
        `;
    } catch (err) {
        console.error("Failed to load user detail:", err);
    }
}

// ===== POPULATE SELECT DROPDOWNS =====
function populateSelects() {
    // Wait for data to load
    const interval = setInterval(() => {
        if (allUsers.length > 0 && allProducts.length > 0) {
            clearInterval(interval);

            // User selects
            const recoSelect = document.getElementById("reco-user-select");
            allUsers.forEach(u => {
                const opt = document.createElement("option");
                opt.value = u.id;
                opt.textContent = `${u.name} (${u.id})`;
                recoSelect.appendChild(opt);
            });

            // Product select
            const simSelect = document.getElementById("similar-product-select");
            allProducts.forEach(p => {
                const opt = document.createElement("option");
                opt.value = p.id;
                opt.textContent = `${p.name} (${p.id})`;
                simSelect.appendChild(opt);
            });
        }
    }, 100);
}

// ===== PERSONALIZED RECOMMENDATIONS =====
async function getRecommendations() {
    const userId = document.getElementById("reco-user-select").value;
    const topN = document.getElementById("reco-topn").value;
    const container = document.getElementById("reco-results");

    if (!userId) {
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">⚠️</span><p>Please select a user</p></div>`;
        return;
    }

    container.innerHTML = `<div class="loading"><div class="loading-spinner"></div></div>`;

    try {
        const res = await fetch(`/api/recommendations/${userId}?top_n=${topN}`);
        const data = await res.json();

        if (data.recommendations.length === 0) {
            container.innerHTML = `<div class="empty-state"><span class="empty-icon">📭</span><p>No recommendations available for this user</p></div>`;
            return;
        }

        container.innerHTML = `
            <div style="margin-bottom:16px;color:var(--text-secondary);font-size:14px;">
                Showing top ${data.recommendations.length} recommendations for <strong style="color:var(--text-primary)">${data.user.name}</strong>
            </div>
            ${data.recommendations.map((rec, i) => {
                const total = rec.breakdown.content + rec.breakdown.collaborative + rec.breakdown.rating + rec.breakdown.search + rec.breakdown.cart;
                const safeTotal = total > 0 ? total : 1;
                return `
                    <div class="reco-card" style="animation-delay: ${i * 0.05}s">
                        <div class="reco-rank ${i < 3 ? "rank-" + (i + 1) : ""}">${i + 1}</div>
                        <div class="reco-info">
                            <div class="reco-product-name">${rec.name}</div>
                            <div class="reco-meta">
                                <span class="product-category cat-${getCategoryClass(rec.category)}">${rec.category}</span>
                                <span>₹${rec.price.toLocaleString("en-IN")}</span>
                                <span>⭐ ${rec.avg_rating}/5</span>
                            </div>
                            <div class="score-breakdown">
                                <div class="score-segment content-seg" style="width:${(rec.breakdown.content / safeTotal) * 100}%" title="Content: ${rec.breakdown.content}"></div>
                                <div class="score-segment collab-seg" style="width:${(rec.breakdown.collaborative / safeTotal) * 100}%" title="Collaborative: ${rec.breakdown.collaborative}"></div>
                                <div class="score-segment rating-seg" style="width:${(rec.breakdown.rating / safeTotal) * 100}%" title="Rating: ${rec.breakdown.rating}"></div>
                                <div class="score-segment search-seg" style="width:${(rec.breakdown.search / safeTotal) * 100}%" title="Search: ${rec.breakdown.search}"></div>
                                <div class="score-segment cart-seg" style="width:${(rec.breakdown.cart / safeTotal) * 100}%" title="Cart: ${rec.breakdown.cart}"></div>
                            </div>
                        </div>
                        <div class="reco-score-section">
                            <div class="reco-score">${rec.score.toFixed(4)}</div>
                            <div class="reco-score-label">Score</div>
                        </div>
                    </div>
                `;
            }).join("")}
            <div style="margin-top:20px;padding:16px;background:var(--bg-card);border:1px solid var(--border-glass);border-radius:var(--radius-md);">
                <div style="font-size:13px;font-weight:600;color:var(--text-secondary);margin-bottom:12px;">SCORE LEGEND</div>
                <div style="display:flex;gap:16px;flex-wrap:wrap;font-size:13px;">
                    <span><span style="display:inline-block;width:12px;height:12px;background:#6366f1;border-radius:2px;margin-right:6px;"></span>Content (35%)</span>
                    <span><span style="display:inline-block;width:12px;height:12px;background:#06b6d4;border-radius:2px;margin-right:6px;"></span>Collaborative (25%)</span>
                    <span><span style="display:inline-block;width:12px;height:12px;background:#10b981;border-radius:2px;margin-right:6px;"></span>Rating (20%)</span>
                    <span><span style="display:inline-block;width:12px;height:12px;background:#f59e0b;border-radius:2px;margin-right:6px;"></span>Search (10%)</span>
                    <span><span style="display:inline-block;width:12px;height:12px;background:#a855f7;border-radius:2px;margin-right:6px;"></span>Cart (10%)</span>
                </div>
            </div>
        `;
    } catch (err) {
        console.error("Failed to get recommendations:", err);
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">❌</span><p>Error fetching recommendations</p></div>`;
    }
}

// ===== SIMILAR PRODUCTS =====
async function getSimilarProducts() {
    const productId = document.getElementById("similar-product-select").value;
    const container = document.getElementById("similar-results");

    if (!productId) {
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">⚠️</span><p>Please select a product</p></div>`;
        return;
    }

    container.innerHTML = `<div class="loading"><div class="loading-spinner"></div></div>`;

    try {
        const res = await fetch(`/api/similar/${productId}`);
        const data = await res.json();

        container.innerHTML = `
            <div class="similar-target">
                <h4>Target Product</h4>
                <div class="similar-target-name">${data.target.name}</div>
                <div style="color:var(--text-secondary);font-size:14px;margin-bottom:8px;">${data.target.category}</div>
                <div class="product-tags">
                    ${data.target.tags.map(t => `<span class="tag">${t}</span>`).join("")}
                </div>
            </div>

            ${data.similar_products.length === 0 ?
                `<div class="empty-state"><span class="empty-icon">🔗</span><p>No similar products found</p></div>` :
                data.similar_products.map((p, i) => `
                    <div class="reco-card" style="animation-delay: ${i * 0.05}s">
                        <div class="reco-rank">${i + 1}</div>
                        <div class="reco-info">
                            <div class="reco-product-name">${p.name}</div>
                            <div class="reco-meta">
                                <span class="product-category cat-${getCategoryClass(p.category)}">${p.category}</span>
                                <span>₹${p.price.toLocaleString("en-IN")}</span>
                                <span>⭐ ${p.avg_rating}/5</span>
                            </div>
                            <div class="similarity-bar-container">
                                <div class="similarity-bar">
                                    <div class="similarity-fill" style="width:${p.similarity * 100}%"></div>
                                </div>
                            </div>
                            <div class="common-tags">
                                ${p.common_tags.map(t => `<span class="common-tag">${t}</span>`).join("")}
                            </div>
                        </div>
                        <div class="reco-score-section">
                            <div class="reco-score">${(p.similarity * 100).toFixed(1)}%</div>
                            <div class="reco-score-label">Jaccard</div>
                        </div>
                    </div>
                `).join("")
            }
        `;
    } catch (err) {
        console.error("Failed to get similar products:", err);
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">❌</span><p>Error fetching similar products</p></div>`;
    }
}

// ===== TRIE SEARCH =====
let searchTimeout = null;

function debounceSearch() {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(searchProducts, 200);
}

async function searchProducts() {
    const query = document.getElementById("search-input").value.trim();
    const container = document.getElementById("search-results");
    const pathContainer = document.getElementById("trie-path");

    // Update trie path visualization
    if (query.length > 0) {
        pathContainer.innerHTML = query.split("").map((char, i) => `
            <span class="trie-char" style="animation-delay: ${i * 0.05}s">${char}</span>
            ${i < query.length - 1 ? '<span class="trie-arrow">→</span>' : ""}
        `).join("") + `<span class="trie-arrow">→</span><span style="color:var(--accent-green);font-size:13px;">🔎 searching...</span>`;
    } else {
        pathContainer.innerHTML = `<span style="color:var(--text-muted);font-size:13px;">Type a prefix to see Trie traversal path</span>`;
        container.innerHTML = `<div class="empty-state"><span class="empty-icon">🔍</span><p>Start typing to search products using Trie autocomplete</p></div>`;
        return;
    }

    try {
        const res = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await res.json();

        // Update path with result count
        pathContainer.innerHTML = query.split("").map((char, i) => `
            <span class="trie-char" style="animation-delay: ${i * 0.05}s">${char}</span>
            ${i < query.length - 1 ? '<span class="trie-arrow">→</span>' : ""}
        `).join("") + `<span class="trie-arrow">→</span><span style="color:var(--accent-green);font-size:13px;">✅ ${data.results.length} match${data.results.length !== 1 ? "es" : ""}</span>`;

        if (data.results.length === 0) {
            container.innerHTML = `<div class="empty-state"><span class="empty-icon">📭</span><p>No products found matching "${query}"</p></div>`;
            return;
        }

        container.innerHTML = data.results.map((p, i) => `
            <div class="reco-card" style="animation-delay: ${i * 0.05}s">
                <div class="reco-rank">${p.id}</div>
                <div class="reco-info">
                    <div class="reco-product-name">${highlightMatch(p.name, query)}</div>
                    <div class="reco-meta">
                        <span class="product-category cat-${getCategoryClass(p.category)}">${p.category}</span>
                        <span>₹${p.price.toLocaleString("en-IN")}</span>
                        <span>⭐ ${p.avg_rating}/5</span>
                    </div>
                    <div class="product-tags" style="margin-top:8px;">
                        ${p.tags.slice(0, 6).map(t => `<span class="tag">${t}</span>`).join("")}
                    </div>
                </div>
            </div>
        `).join("");

    } catch (err) {
        console.error("Search failed:", err);
    }
}

function highlightMatch(text, query) {
    const idx = text.toLowerCase().indexOf(query.toLowerCase());
    if (idx === -1) return text;
    const before = text.slice(0, idx);
    const match = text.slice(idx, idx + query.length);
    const after = text.slice(idx + query.length);
    return `${before}<span style="background:rgba(99,102,241,0.3);padding:0 2px;border-radius:3px;">${match}</span>${after}`;
}
