// Tarnab Chabara - Main JavaScript
// ===============================

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all modules
    initThreeCanvas();
    initMobileMenu();
    initProductQuickView();
    initCart();
    initWishlist();
    initImageGallery();
    initProductTabs();
    initQuantitySelector();
    initFaqAccordion();
    initSearch();
    initSlider();
    initScrollEffects();
});

// ===============================
// Three.js Canvas Animation
// ===============================
function initThreeCanvas() {
    const container = document.getElementById('three-canvas-container');
    if (!container) return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 1000);
    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.appendChild(renderer.domElement);

    // Create floating particles/fabric texture effect
    const particlesGeometry = new THREE.BufferGeometry();
    const particleCount = 500;
    const posArray = new Float32Array(particleCount * 3);
    
    for(let i = 0; i < particleCount * 3; i++) {
        posArray[i] = (Math.random() - 0.5) * 15;
    }
    
    particlesGeometry.setAttribute('position', new THREE.BufferAttribute(posArray, 3));
    
    const particlesMaterial = new THREE.PointsMaterial({
        size: 0.02,
        color: 0xFFD700,
        transparent: true,
        opacity: 0.6
    });
    
    const particlesMesh = new THREE.Points(particlesGeometry, particlesMaterial);
    scene.add(particlesMesh);

    camera.position.z = 5;

    // Animation
    let mouseX = 0;
    let mouseY = 0;

    document.addEventListener('mousemove', (e) => {
        mouseX = e.clientX / window.innerWidth - 0.5;
        mouseY = e.clientY / window.innerHeight - 0.5;
    });

    function animate() {
        requestAnimationFrame(animate);
        
        particlesMesh.rotation.y += 0.0005;
        particlesMesh.rotation.x += 0.0002;
        
        camera.position.x += (mouseX * 0.5 - camera.position.x) * 0.05;
        camera.position.y += (-mouseY * 0.5 - camera.position.y) * 0.05;
        
        renderer.render(scene, camera);
    }
    
    animate();

    // Handle resize
    window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
    });
}

// ===============================
// Mobile Menu Toggle
// ===============================
function initMobileMenu() {
    const toggle = document.querySelector('.mobile-menu-toggle');
    const nav = document.querySelector('.main-nav');
    
    if (!toggle || !nav) return;

    toggle.addEventListener('click', () => {
        toggle.classList.toggle('active');
        nav.classList.toggle('active');
    });

    // Close menu on link click
    nav.querySelectorAll('a').forEach(link => {
        link.addEventListener('click', () => {
            toggle.classList.remove('active');
            nav.classList.remove('active');
        });
    });
}

// ===============================
// Quick View Modal
// ===============================
function initProductQuickView() {
    const modal = document.getElementById('quick-view-modal');
    const closeBtn = modal?.querySelector('.modal-close');
    const content = document.getElementById('quick-view-content');
    
    if (!modal || !closeBtn || !content) return;

    closeBtn.addEventListener('click', () => {
        modal.classList.remove('active');
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
}

function quickView(productId) {
    const modal = document.getElementById('quick-view-modal');
    const content = document.getElementById('quick-view-content');
    
    if (!modal || !content) return;

    fetch(`/api/products?id=${productId}`)
        .then(res => res.json())
        .then(data => {
            content.innerHTML = `
                <div class="quick-view-product">
                    <div class="quick-view-image">
                        <img src="${data.thumbnail || '/static/images/product-placeholder.jpg'}" alt="${data.name}">
                    </div>
                    <div class="quick-view-info">
                        <h3>${data.name}</h3>
                        <div class="quick-view-price">
                            <span>₹${data.price}</span>
                            ${data.compare_price ? `<span class="original">₹${data.compare_price}</span>` : ''}
                        </div>
                        <p>${data.short_description || ''}</p>
                        <button class="btn btn-primary" onclick="addToCart(${data.id})">
                            <i class="fas fa-shopping-bag"></i> Add to Cart
                        </button>
                    </div>
                </div>
            `;
            modal.classList.add('active');
        })
        .catch(err => console.error('Error loading product:', err));
}

// ===============================
// Cart Functions
// ===============================
function initCart() {
    // Already handled in template forms
}

function addToCart(productId, variantId = null, quantity = 1) {
    fetch('/api/cart/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId, variant_id: variantId, quantity: quantity })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showAlert('Added to cart!', 'success');
            updateCartCount(data.cart_count);
        } else {
            showAlert(data.message || 'Error adding to cart', 'error');
        }
    })
    .catch(err => showAlert('Error adding to cart', 'error'));
}

function updateCart(cartId, quantity) {
    fetch('/api/cart/update', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_id: cartId, quantity: quantity })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            if (quantity <= 0) {
                location.reload();
            } else {
                updateCartCount(data.cart_count);
            }
        }
    });
}

function removeFromCart(cartId) {
    if (!confirm('Remove this item from cart?')) return;
    
    fetch('/api/cart/remove', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ cart_id: cartId })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            location.reload();
        }
    });
}

function applyCoupon() {
    const code = document.getElementById('coupon-code')?.value;
    if (!code) {
        showAlert('Please enter a coupon code', 'error');
        return;
    }
    
    fetch('/api/coupon/apply', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: code })
    })
    .then(res => res.json())
    .then(data => {
        if (data.valid) {
            showAlert(`Coupon applied! You save ₹${data.discount}`, 'success');
            location.reload();
        } else {
            showAlert(data.message, 'error');
        }
    });
}

function updateCartCount(count) {
    const cartCountEl = document.querySelector('.cart-count');
    if (cartCountEl) {
        cartCountEl.textContent = count;
    }
}

// ===============================
// Wishlist Functions
// ===============================
function initWishlist() {
    // Handled by template links
}

function addToWishlist(productId) {
    if (!isLoggedIn()) {
        window.location.href = `/login?next=${window.location.pathname}`;
        return;
    }

    fetch('/api/wishlist/add', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ product_id: productId })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            showAlert(data.action === 'added' ? 'Added to wishlist!' : 'Removed from wishlist', 'success');
        }
    })
    .catch(err => showAlert('Error updating wishlist', 'error'));
}

function removeFromWishlist(productId) {
    if (!confirm('Remove from wishlist?')) return;
    addToWishlist(productId);
}

// ===============================
// Image Gallery
// ===============================
function initImageGallery() {
    const thumbnails = document.querySelectorAll('.thumbnail img');
    const mainImage = document.getElementById('main-product-image');
    
    if (!thumbnails.length || !mainImage) return;

    thumbnails.forEach(thumb => {
        thumb.addEventListener('click', () => {
            mainImage.src = thumb.src;
            document.querySelectorAll('.thumbnail').forEach(t => t.classList.remove('active'));
            thumb.closest('.thumbnail').classList.add('active');
        });
    });
}

function changeImage(src) {
    const mainImage = document.getElementById('main-product-image');
    if (mainImage) {
        mainImage.src = src;
    }
}

// ===============================
// Product Tabs
// ===============================
function initProductTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabPanels = document.querySelectorAll('.tab-panel');
    
    if (!tabBtns.length) return;

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.dataset.tab;
            
            tabBtns.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            tabPanels.forEach(panel => {
                panel.classList.remove('active');
                if (panel.id === tabId) {
                    panel.classList.add('active');
                }
            });
        });
    });
}

// ===============================
// Quantity Selector
// ===============================
function initQuantitySelector() {
    // Handled inline in template
}

function decreaseQuantity() {
    const input = document.getElementById('product-quantity');
    if (input && input.value > 1) {
        input.value = parseInt(input.value) - 1;
    }
}

function increaseQuantity() {
    const input = document.getElementById('product-quantity');
    const max = parseInt(input?.max || 99);
    if (input && parseInt(input.value) < max) {
        input.value = parseInt(input.value) + 1;
    }
}

// ===============================
// FAQ Accordion
// ===============================
function initFaqAccordion() {
    const faqQuestions = document.querySelectorAll('.faq-question');
    
    if (!faqQuestions.length) return;

    faqQuestions.forEach(question => {
        question.addEventListener('click', () => {
            const item = question.closest('.faq-item');
            item.classList.toggle('active');
        });
    });
}

// ===============================
// Search
// ===============================
function initSearch() {
    const searchInput = document.querySelector('#search-input');
    const searchDropdown = document.querySelector('.search-dropdown');
    
    if (!searchInput) return;

    // Typewriter placeholder cycling
    const phrases = [
        'silk sarees...',
        'bridal lehengas...',
        'designer kurtis...',
        'evening gowns...',
        'festive wear...',
        'cotton suits...'
    ];
    let phraseIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let typeTimeout;

    function typeEffect() {
        const current = phrases[phraseIndex];
        if (isDeleting) {
            charIndex--;
        } else {
            charIndex++;
        }
        searchInput.placeholder = current.substring(0, charIndex) + (isDeleting ? '' : '|');
        if (!isDeleting && charIndex === current.length) {
            isDeleting = true;
            typeTimeout = setTimeout(typeEffect, 2000);
        } else if (isDeleting && charIndex === 0) {
            isDeleting = false;
            phraseIndex = (phraseIndex + 1) % phrases.length;
            typeTimeout = setTimeout(typeEffect, 300);
        } else {
            const speed = isDeleting ? 40 : 80;
            typeTimeout = setTimeout(typeEffect, speed);
        }
    }

    // Start only if input is empty and not focused
    if (!searchInput.value) {
        searchInput.placeholder = '';
        setTimeout(typeEffect, 500);
    }

    // Stop typewriter on focus, show normal placeholder
    searchInput.addEventListener('focus', () => {
        clearTimeout(typeTimeout);
        searchInput.placeholder = 'Search products...';
    });

    searchInput.addEventListener('blur', () => {
        if (!searchInput.value) {
            searchInput.placeholder = '';
            setTimeout(typeEffect, 500);
        }
    });

    let searchTimeout;

    searchInput.addEventListener('input', (e) => {
        clearTimeout(searchTimeout);
        
        const query = e.target.value;
        if (query.length < 2) return;

        searchTimeout = setTimeout(() => {
            fetch(`/api/search?q=${encodeURIComponent(query)}`)
                .then(res => res.json())
                .then(data => {
                    displaySearchResults(data);
                });
        }, 300);
    });

    searchInput.addEventListener('blur', () => {
        setTimeout(() => {
            hideSearchResults();
        }, 200);
    });
}

function displaySearchResults(data) {
    let resultsEl = document.getElementById('search-results');
    
    if (!resultsEl) {
        resultsEl = document.createElement('div');
        resultsEl.id = 'search-results';
        resultsEl.className = 'search-results-dropdown';
        searchInput.parentNode.appendChild(resultsEl);
    }

    const html = `
        ${data.products.length ? `
            <div class="search-section">
                <h4>Products</h4>
                ${data.products.map(p => `
                    <a href="/product/${p.slug}" class="search-result-item">
                        <img src="${p.thumbnail || '/static/images/product-placeholder.jpg'}">
                        <div>
                            <span>${p.name}</span>
                            <small>₹${p.price}</small>
                        </div>
                    </a>
                `).join('')}
            </div>
        ` : ''}
    `;

    resultsEl.innerHTML = html;
    resultsEl.style.display = html ? 'block' : 'none';
}

function hideSearchResults() {
    const resultsEl = document.getElementById('search-results');
    if (resultsEl) {
        resultsEl.style.display = 'none';
    }
}

// ===============================
// Hero Slider
// ===============================
function initSlider() {
    const slider = document.querySelector('.hero-slider');
    if (!slider) return;

    const slides = slider.querySelectorAll('.hero-slide');
    const prevBtn = slider.querySelector('.slider-prev');
    const nextBtn = slider.querySelector('.slider-next');
    const dotsContainer = slider.querySelector('.slider-dots');
    
    if (slides.length <= 1) return;

    let currentSlide = 0;

    // Create dots
    slides.forEach((_, i) => {
        const dot = document.createElement('div');
        dot.className = `slider-dot ${i === 0 ? 'active' : ''}`;
        dot.addEventListener('click', () => goToSlide(i));
        dotsContainer.appendChild(dot);
    });

    function goToSlide(index) {
        slides.forEach((slide, i) => {
            slide.style.display = i === index ? 'block' : 'none';
        });
        
        document.querySelectorAll('.slider-dot').forEach((dot, i) => {
            dot.classList.toggle('active', i === index);
        });
        
        currentSlide = index;
    }

    function nextSlide() {
        goToSlide((currentSlide + 1) % slides.length);
    }

    function prevSlide() {
        goToSlide((currentSlide - 1 + slides.length) % slides.length);
    }

    if (nextBtn) nextBtn.addEventListener('click', nextSlide);
    if (prevBtn) prevBtn.addEventListener('click', prevSlide);

    // Autoadvance
    setInterval(nextSlide, 5000);
}

// ===============================
// Scroll Effects
// ===============================
function initScrollEffects() {
    const header = document.querySelector('.main-header');
    if (!header) return;

    let lastScroll = 0;

    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > 100) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
        
        lastScroll = currentScroll;
    });

    // Animate on scroll
    const animatedElements = document.querySelectorAll('.product-card, .service-card, .portfolio-card, .blog-card');
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('animate');
            }
        });
    }, { threshold: 0.1 });

    animatedElements.forEach(el => observer.observe(el));
}

// ===============================
// Utility Functions
// ===============================
function isLoggedIn() {
    return document.body.classList.contains('logged-in') || 
           !!document.querySelector('.account-dropdown a[href="/account"]');
}

function showAlert(message, type = 'info') {
    // Remove existing alerts
    document.querySelectorAll('.alert').forEach(a => a.remove());

    const alert = document.createElement('div');
    alert.className = `alert alert-${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'info'}`;
    alert.innerHTML = message;

    document.body.appendChild(alert);

    // Auto-remove after 3 seconds
    setTimeout(() => {
        alert.remove();
    }, 3000);
}

function showNewAddressForm() {
    const form = document.getElementById('new-address-form');
    if (form) {
        form.style.display = form.style.display === 'none' ? 'block' : 'none';
    }
}

function previewImage(input) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        reader.onload = (e) => {
            const preview = document.getElementById('profile-preview');
            if (preview) {
                preview.src = e.target.result;
            }
        };
        reader.readAsDataURL(input.files[0]);
    }
}

function markHelpful(reviewId) {
    fetch('/api/review/helpful', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ review_id: reviewId })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            location.reload();
        }
    });
}

// Make functions available globally
window.quickView = quickView;
window.addToCart = addToCart;
window.addToWishlist = addToWishlist;
window.removeFromWishlist = removeFromWishlist;
window.changeImage = changeImage;
window.decreaseQuantity = decreaseQuantity;
window.increaseQuantity = increaseQuantity;
window.updateQuantity = updateCart;
window.removeFromCart = removeFromCart;
window.applyCoupon = applyCoupon;
window.showNewAddressForm = showNewAddressForm;
window.previewImage = previewImage;
window.markHelpful = markHelpful;