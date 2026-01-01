let products = [];

// Load semua produk
function loadProducts() {
    fetch('/api/products')
        .then(res => res.json())
        .then(data => {
            products = data;
            displayProducts(products);
        })
        .catch(err => console.error("Error load products:", err));
}

// Tampilkan rekomendasi
function displayRecommendations() {
    fetch('/api/recommendations')
        .then(res => res.json())
        .then(data => {
            const container = document.getElementById('rekomendasi-list');
            if (!container) return;

            container.innerHTML = data.map(generateProductCard).join('');
        })
        .catch(err => console.error("Error load recommendations:", err));
}

// Buat card produk
function generateProductCard(product) {
    return `
    <div class="product" onclick="goToDetail(${product.id})">
        <img src="${product.image_url}" alt="${product.name}">
        <h3>${product.name}</h3>
        <p>${product.description}</p>
        <strong>Rp ${Number(product.price).toLocaleString('id-ID')}</strong>
        <button>
            Lihat Detail
        </button>
    </div>`;
}

function goToDetail(id) {
    window.location.href = `/product/${id}`;
}

// Tampilkan semua produk
function displayProducts(list) {
    const container = document.getElementById('produk-list');
    if (!container) return;
    container.innerHTML = list.map(generateProductCard).join('');
}

// Filter produk
function filterProducts() {
    const search = document.getElementById("search").value.toLowerCase();
    const category = document.getElementById("category").value;
    const items = document.querySelectorAll(".product");

    items.forEach(item => {
        const name = item.dataset.name;
        const cat = item.dataset.category;
        item.style.display = (name.includes(search) && (category === "" || cat === category)) ? "block" : "none";
    });
}

// Tambah ke keranjang
function productImage(name) {

    const file = name
        .toLowerCase()
        .replace(/^kue\s+/i, '')      // hapus "kue "
        .replace(/\s+/g, '_');         // spasi → _ // aman

    return `/static/img/${file}.jpg`;
}

function addToCart(id, name, price) {
    const image = productImage(name)
    fetch('/add-to-cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
         body: JSON.stringify({ id, name, price, image })
    })
    .then(res => {
        if (res.redirected) {
            window.location.href = res.url; // redirect ke login
            return;
        }
        return res.json();
    })
    .then(() => {
        loadCartCount();
        alert('Produk ditambahkan ke keranjang');
    })
    .catch(err => console.error(err));
}

function updateQty(id, qty) {
    fetch('/update-cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id, qty })
    }).then(() => location.reload());
}

function removeFromCart(id) {
    fetch('/remove-cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ id: id })
    })
    .then(res => res.json())
    .then(() => location.reload());
}

function loadCartCount() {
    if (
        window.location.pathname === '/cart' ||
        window.location.pathname === '/checkout'
    ) {
        const badge = document.getElementById('cart-count');
        if (badge) badge.style.display = 'none';
        return;
    }

    fetch('/cart-count')
        .then(res => res.json())
        .then(data => {
            const badge = document.getElementById('cart-count');
            if (!badge) return;

            if (data.count > 0) {
                badge.innerText = data.count;
                badge.style.display = 'inline-block';
            } else {
                badge.style.display = 'none';
            }
        });
}

//menu togle
function toggleMenu() {
    document.getElementById('navMenu').classList.toggle('active');
}

// user toggle
function toggleUserMenu() {
    document.getElementById('userDropdown').classList.toggle('active');
}

// toggle accordion

// auto close saat klik luar
document.addEventListener('click', function (e) {
    const avatar = document.querySelector('.user-avatar');
    const dropdown = document.getElementById('userDropdown');

    if (dropdown && !avatar.contains(e.target) && !dropdown.contains(e.target)) {
        dropdown.classList.remove('active');
    }
});

// Panggil saat halaman siap
document.addEventListener('DOMContentLoaded', () => {
    loadProducts();
    displayRecommendations();
    loadCartCount();
});
