from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from datetime import datetime
import uuid

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = 'tarnab-chabara-secret-key-2026'

# ====== Hardcoded Sample Data ======

sliders = [
    {'id': 1, 'title': 'Elegance Redefined', 'subtitle': 'New Collection 2026', 'description': 'Discover our latest collection of handcrafted ethnic wear. Where tradition meets contemporary style.', 'button_text': 'Shop Now', 'link': '/products', 'sort_order': 1, 'is_active': 1, 'image': None},
    {'id': 2, 'title': 'Bridal Dreams', 'subtitle': 'Make Your Day Special', 'description': 'Exclusive bridal collection featuring designer lehengas, sarees and couture pieces for your perfect day.', 'button_text': 'Explore Bridal', 'link': '/products?category=2', 'sort_order': 2, 'is_active': 1, 'image': None},
    {'id': 3, 'title': 'Festive Special', 'subtitle': 'Celebrate in Style', 'description': 'Get ready for the festive season with our vibrant collection. Up to 30% off on selected items.', 'button_text': 'Shop Sale', 'link': '/products', 'sort_order': 3, 'is_active': 1, 'image': None},
]

categories = [
    {'id': 1, 'name': 'Sarees', 'slug': 'sarees', 'sort_order': 1, 'is_active': 1},
    {'id': 2, 'name': 'Lehengas', 'slug': 'lehengas', 'sort_order': 2, 'is_active': 1},
    {'id': 3, 'name': 'Kurtis', 'slug': 'kurtis', 'sort_order': 3, 'is_active': 1},
    {'id': 4, 'name': 'Gowns', 'slug': 'gowns', 'sort_order': 4, 'is_active': 1},
]

cat_lookup = {c['id']: c for c in categories}
all_products = [
    {'id': 1, 'name': 'Royal Silk Saree', 'slug': 'royal-silk-saree', 'sku': 'TCSILK001', 'price': 8999, 'compare_price': 12999, 'category_id': 1, 'stock': 10, 'low_stock_threshold': 5, 'is_featured': 1, 'is_new': 1, 'is_bestseller': 0, 'is_sale': 1, 'discount_percent': 31, 'description': 'Exquisite handwoven silk saree with intricate zari work. Perfect for weddings and festive occasions.', 'thumbnail': None, 'rating': 4.5, 'review_count': 12, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[1]},
    {'id': 2, 'name': 'Designer Lehenga', 'slug': 'designer-lehenga', 'sku': 'TCLEH001', 'price': 12999, 'compare_price': 18999, 'category_id': 2, 'stock': 5, 'low_stock_threshold': 5, 'is_featured': 1, 'is_new': 1, 'is_bestseller': 0, 'is_sale': 1, 'discount_percent': 32, 'description': 'Stunning designer lehenga with heavy embroidery and mirror work. A showstopper for any celebration.', 'thumbnail': None, 'rating': 4.8, 'review_count': 8, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[2]},
    {'id': 3, 'name': 'Cotton Kurti', 'slug': 'cotton-kurti', 'sku': 'TCKUR001', 'price': 1999, 'compare_price': None, 'category_id': 3, 'stock': 20, 'low_stock_threshold': 5, 'is_featured': 1, 'is_new': 1, 'is_bestseller': 0, 'is_sale': 0, 'discount_percent': 0, 'description': 'Comfortable cotton kurti with modern design. Ideal for daily wear with a touch of elegance.', 'thumbnail': None, 'rating': 4.2, 'review_count': 15, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[3]},
    {'id': 4, 'name': 'Evening Gown', 'slug': 'evening-gown', 'sku': 'TCGWN001', 'price': 7999, 'compare_price': 9999, 'category_id': 4, 'stock': 8, 'low_stock_threshold': 5, 'is_featured': 0, 'is_new': 1, 'is_bestseller': 1, 'is_sale': 1, 'discount_percent': 20, 'description': 'Elegant evening gown with sequin work. Make a statement at your next party or event.', 'thumbnail': None, 'rating': 4.6, 'review_count': 6, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[4]},
    {'id': 5, 'name': 'Embroidered Saree', 'slug': 'embroidered-saree', 'sku': 'TCSILK002', 'price': 5499, 'compare_price': 7499, 'category_id': 1, 'stock': 15, 'low_stock_threshold': 5, 'is_featured': 0, 'is_new': 0, 'is_bestseller': 0, 'is_sale': 1, 'discount_percent': 27, 'description': 'Beautiful embroidered saree with floral patterns. Lightweight and easy to carry.', 'thumbnail': None, 'rating': 4.3, 'review_count': 9, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[1]},
    {'id': 6, 'name': 'Party Wear Lehenga', 'slug': 'party-wear-lehenga', 'sku': 'TCLEH002', 'price': 15999, 'compare_price': 21999, 'category_id': 2, 'stock': 3, 'low_stock_threshold': 5, 'is_featured': 0, 'is_new': 0, 'is_bestseller': 1, 'is_sale': 1, 'discount_percent': 27, 'description': 'Glamorous party wear lehenga with stone work and sequins. Perfect for receptions.', 'thumbnail': None, 'rating': 4.9, 'review_count': 4, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[2]},
    {'id': 7, 'name': 'Anarkali Kurti', 'slug': 'anarkali-kurti', 'sku': 'TCKUR002', 'price': 2999, 'compare_price': 3999, 'category_id': 3, 'stock': 12, 'low_stock_threshold': 5, 'is_featured': 1, 'is_new': 0, 'is_bestseller': 0, 'is_sale': 0, 'discount_percent': 25, 'description': "Floor-length Anarkali kurti with delicate embroidery. A timeless classic.", 'thumbnail': None, 'rating': 4.4, 'review_count': 10, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[3]},
    {'id': 8, 'name': 'Designer Gown', 'slug': 'designer-gown', 'sku': 'TCGWN002', 'price': 14999, 'compare_price': 19999, 'category_id': 4, 'stock': 4, 'low_stock_threshold': 5, 'is_featured': 1, 'is_new': 0, 'is_bestseller': 1, 'is_sale': 0, 'discount_percent': 25, 'description': 'Luxurious designer gown with French lace and beadwork. For those who demand the best.', 'thumbnail': None, 'rating': 4.7, 'review_count': 7, 'view_count': 0, 'sale_count': 0, 'is_active': 1, 'category': cat_lookup[4]},
]

portfolio_items = [
    {'id': 1, 'title': 'Bridal Collection 2026', 'slug': 'bridal-collection-2026', 'description': 'Exclusive bridal wear collection featuring handcrafted lehengas and sarees for your special day.', 'category': 'Bridal', 'thumbnail': None, 'is_featured': 1, 'images': None, 'client_name': None, 'link': None, 'created_at': '2026-05-01'},
    {'id': 2, 'title': 'Summer Festive Collection', 'slug': 'summer-festive-collection', 'description': 'Vibrant festive wear with bright colors and lightweight fabrics for summer celebrations.', 'category': 'Festive', 'thumbnail': None, 'is_featured': 1, 'images': None, 'client_name': None, 'link': None, 'created_at': '2026-04-15'},
    {'id': 3, 'title': 'Contemporary Fusion Line', 'slug': 'contemporary-fusion-line', 'description': 'Modern traditional wear blending classic designs with contemporary silhouettes.', 'category': 'Fusion', 'thumbnail': None, 'is_featured': 1, 'images': None, 'client_name': None, 'link': None, 'created_at': '2026-03-20'},
    {'id': 4, 'title': 'Winter Wedding Series', 'slug': 'winter-wedding-series', 'description': 'Rich velvet and brocade pieces crafted for winter weddings and receptions.', 'category': 'Bridal', 'thumbnail': None, 'is_featured': 0, 'images': None, 'client_name': None, 'link': None, 'created_at': '2026-02-10'},
    {'id': 5, 'title': 'Casual Elegance Range', 'slug': 'casual-elegance-range', 'description': 'Everyday wear with a touch of sophistication. Comfortable yet stylish.', 'category': 'Casual', 'thumbnail': None, 'is_featured': 0, 'images': None, 'client_name': None, 'link': None, 'created_at': '2026-01-05'},
    {'id': 6, 'title': 'Festival Special Edit', 'slug': 'festival-special-edit', 'description': 'Curated collection for Diwali, Eid and other festive celebrations.', 'category': 'Festive', 'thumbnail': None, 'is_featured': 0, 'images': None, 'client_name': None, 'link': None, 'created_at': '2025-12-01'},
]

testimonials = [
    {'id': 1, 'name': 'Priya Sharma', 'designation': 'Software Engineer', 'message': 'Absolutely love the quality and designs! The silk saree I ordered is breathtaking. Will definitely order again.', 'rating': 5, 'is_featured': 1, 'image': None},
    {'id': 2, 'name': 'Anita Patel', 'designation': 'Business Owner', 'message': 'Great customer service and amazing quality. The custom stitching service exceeded my expectations!', 'rating': 5, 'is_featured': 1, 'image': None},
    {'id': 3, 'name': 'Meera Joshi', 'designation': 'Doctor', 'message': 'The bridal lehenga was perfect for my sister wedding. Everyone complimented the outfit. Thank you Tarnab Chabara!', 'rating': 5, 'is_featured': 1, 'image': None},
    {'id': 4, 'name': 'Kavita Reddy', 'designation': 'Teacher', 'message': 'Beautiful collection and reasonable prices. The cotton kurtis are my new favorite for daily wear.', 'rating': 4, 'is_featured': 1, 'image': None},
    {'id': 5, 'name': 'Sunita Verma', 'designation': 'Homemaker', 'message': 'I have been a customer for years. The quality and consistency is remarkable. Highly recommended!', 'rating': 5, 'is_featured': 0, 'image': None},
]

services = [
    {'id': 1, 'name': 'Custom Stitching', 'slug': 'custom-stitching', 'description': 'Get your outfits custom tailored to your measurements. Perfect fit guaranteed.', 'short_description': 'Personalized stitching service', 'price': 500, 'price_unit': None, 'duration': '3-5 days', 'icon': 'fa-scissors', 'is_featured': 1, 'is_active': 1},
    {'id': 2, 'name': 'Bridal Styling', 'slug': 'bridal-styling', 'description': 'Complete bridal consultation including outfit design, accessories and makeup coordination.', 'short_description': 'Full bridal styling package', 'price': 5000, 'price_unit': None, 'duration': 'Full day', 'icon': 'fa-gem', 'is_featured': 1, 'is_active': 1},
    {'id': 3, 'name': 'Fashion Consultation', 'slug': 'fashion-consultation', 'description': 'Professional fashion advice on wardrobe building, color analysis and style enhancement.', 'short_description': 'One-on-one consultation', 'price': 1500, 'price_unit': None, 'duration': '1 hour', 'icon': 'fa-chart-line', 'is_featured': 1, 'is_active': 1},
]

faqs = [
    {'id': 1, 'question': 'What is your return policy?', 'answer': 'We offer 7-day easy returns on all products. Items must be unused with tags attached. Custom stitched items are non-returnable.', 'category': 'Returns', 'is_active': 1},
    {'id': 2, 'question': 'Do you offer international shipping?', 'answer': 'Yes, we ship worldwide. International shipping takes 7-14 business days and costs vary by destination.', 'category': 'Shipping', 'is_active': 1},
    {'id': 3, 'question': 'How can I track my order?', 'answer': 'Once your order is shipped, you will receive a tracking number via email and SMS. You can track it on our website.', 'category': 'Orders', 'is_active': 1},
    {'id': 4, 'question': 'What payment methods do you accept?', 'answer': 'We accept all major credit cards, debit cards, UPI (Google Pay, PhonePe, Paytm), net banking, and Cash on Delivery.', 'category': 'Payment', 'is_active': 1},
    {'id': 5, 'question': 'How do I book a consultation?', 'answer': 'You can book an appointment through our website or call us at +91 98765 43210. We offer both in-store and virtual consultations.', 'category': 'Services', 'is_active': 1},
    {'id': 6, 'question': 'Do you provide stitching for custom sizes?', 'answer': 'Yes, we offer custom stitching services. Visit our Services page to book an appointment with our master tailors.', 'category': 'Services', 'is_active': 1},
]

from datetime import datetime as dt
blog_posts = [
    {'id': 1, 'title': '5 Tips for Choosing the Perfect Bridal Lehenga', 'slug': 'bridal-lehenga-tips', 'content': 'Choosing the perfect bridal lehenga is one of the most important decisions for your wedding. Here are our top tips to help you find the one.\n\n1. Know Your Body Type: Understanding your body shape helps you choose a lehenga that flatters your figure. A-line lehengas suit most body types, while mermaid cuts are perfect for pear-shaped bodies.\n\n2. Choose the Right Color: While red is traditional, don\'t be afraid to explore pastels, pinks, and even golds. The key is to choose a color that complements your skin tone.\n\n3. Focus on Fabric: The fabric determines how the lehenga falls and moves. Silk and velvet are perfect for winter weddings, while chiffon and georgette work well for summer.\n\n4. Embroidery Matters: Heavy embroidery can make you look larger, while light, strategic embroidery can create a slimming effect. Choose wisely.\n\n5. Comfort is Key: You\'ll be wearing this for hours. Make sure you can sit, walk, and dance comfortably.', 'excerpt': 'Expert tips to find your dream bridal lehenga for the big day.', 'author': 'Tarnab Chabara', 'category': 'Fashion Tips', 'image': None, 'is_published': 1, 'published_at': None, 'created_at': dt(2026, 5, 1, 10, 0, 0), 'view_count': 245, 'tags': 'bridal,lehenga,wedding,fashion,tips'},
    {'id': 2, 'title': 'Summer Fashion Trends 2026', 'slug': 'summer-fashion-trends-2026', 'content': 'Stay ahead of the fashion curve with our guide to the hottest summer trends of 2026.\n\nThis summer is all about vibrant colors, breathable fabrics, and versatile silhouettes. Here what is trending:\n\nBright Hues: Think sunny yellows, electric blues, and hot pinks. Summer 2026 is not the time to be subtle.\n\nSustainable Fashion: Eco-friendly fabrics like organic cotton, bamboo silk, and recycled materials are taking center stage.\n\nLightweight Layers: Layered looks with lightweight fabrics create dimension without the heat.\n\nStatement Sleeves: Puff sleeves, bell sleeves, and bishop sleeves are dominating the fashion scene.\n\nMix and Match: Gone are the days of matching sets. Mix contrasting colors and patterns for a unique look.', 'excerpt': 'Discover the hottest fashion trends for summer 2026.', 'author': 'Tarnab Chabara', 'category': 'Trends', 'image': None, 'is_published': 1, 'published_at': None, 'created_at': dt(2026, 5, 10, 14, 0, 0), 'view_count': 189, 'tags': 'summer,fashion,trends,2026,style'},
    {'id': 3, 'title': 'The Art of Saree Draping: A Complete Guide', 'slug': 'saree-draping-guide', 'content': 'The saree is a timeless garment that has been a staple of Indian fashion for centuries. Here is a complete guide to draping it perfectly.\n\nDifferent regions have different draping styles. The Nivi style from Andhra Pradesh is the most popular, but there are dozens of other beautiful styles to explore.\n\nChoosing the Right Saree: For beginners, a lightweight silk or cotton saree is easier to manage. Once you are comfortable, you can experiment with heavier fabrics.\n\nEssential Accessories: A good quality petticoat and blouse are essential. The petticoat should be tied tightly at the natural waist, and the blouse should fit perfectly.\n\nStep-by-Step Guide: Start by tucking the saree into the petticoat at the navel, make pleats, wrap around, and create the pallu. Practice makes perfect!\n\nCare Tips: Always dry clean your silk sarees. Store them in a cool, dry place wrapped in uslin cloth.', 'excerpt': 'Master the art of saree draping with our comprehensive guide.', 'author': 'Tarnab Chabara', 'category': 'Fashion Tips', 'image': None, 'is_published': 1, 'published_at': None, 'created_at': dt(2026, 5, 15, 9, 30, 0), 'view_count': 312, 'tags': 'saree,draping,guide,fashion,indian'},
    {'id': 4, 'title': 'Wedding Season Special: What to Wear', 'slug': 'wedding-season-what-to-wear', 'content': 'Wedding season is here, and we have got you covered with outfit ideas for every event.\n\nEngagement: A stunning lehenga or anarkali in pastel shades. Think mint green, blush pink, or powder blue.\n\nMehendi: Go bright and colorful. A vibrant yellow or orange kurri set with mirror work is perfect.\n\nSangeet: This is your time to shine. A heavily embellished lehenga or a glamorous gown will make you the center of attention.\n\nWedding: For the main event, traditional red or maroon is always a winner. A silk saree or a bridal lehenga with gold jewelry completes the look.\n\nReception: A contemporary gown or a designer saree in rich jewel tones like emerald, sapphire, or ruby.', 'excerpt': 'Your complete guide to wedding season outfits for every event.', 'author': 'Tarnab Chabara', 'category': 'Trends', 'image': None, 'is_published': 1, 'published_at': None, 'created_at': dt(2026, 5, 20, 11, 0, 0), 'view_count': 178, 'tags': 'wedding,season,outfits,guide,events'},
]

reviews = [
    {'id': 1, 'user_id': 1, 'product_id': 1, 'rating': 5, 'title': 'Absolutely Stunning!', 'comment': 'The silk saree is even more beautiful in person. The zari work is exquisite and the fabric feels luxurious. Highly recommended!', 'is_approved': 1, 'helpful_count': 0},
    {'id': 2, 'user_id': 1, 'product_id': 2, 'rating': 5, 'title': 'Perfect for my wedding', 'comment': 'I wore this lehenga for my reception and received countless compliments. The embroidery is breathtaking.', 'is_approved': 1, 'helpful_count': 0},
    {'id': 3, 'user_id': 1, 'product_id': 3, 'rating': 4, 'title': 'Great everyday wear', 'comment': 'Comfortable and stylish. The cotton fabric is perfect for daily wear. Wash care is easy too.', 'is_approved': 1, 'helpful_count': 0},
    {'id': 4, 'user_id': 1, 'product_id': 4, 'rating': 5, 'title': 'Party Perfection', 'comment': 'This gown made me feel like a celebrity at the party. The fit is perfect and the sequin work is stunning.', 'is_approved': 1, 'helpful_count': 0},
]


class AnonymousUser:
    is_authenticated = False
    is_admin = False
    id = None
    username = 'Guest'
    email = ''
    profile_image = None
    wallet_balance = 0
    def get_full_name(self):
        return 'Guest User'

current_user = AnonymousUser()

def get_cart_count():
    cart = session.get('cart', {})
    return sum(cart.values())


@app.context_processor
def inject_globals():
    return {'get_cart_count': get_cart_count, 'enumerate': enumerate, 'now': datetime.now, 'current_user': current_user}


@app.route('/')
def index():
    featured = [p for p in all_products if p['is_featured']][:8]
    new = [p for p in all_products if p['is_new']][:8]
    sale = [p for p in all_products if p['is_sale']][:8]
    featured_services = [s for s in services if s['is_featured'] and s['is_active']]
    featured_portfolio = [p for p in portfolio_items if p['is_featured']][:6]
    featured_testimonials = [t for t in testimonials if t['is_featured']]
    return render_template('index.html', sliders=sliders, featured_products=featured,
                     new_products=new, sale_products=sale,
                     categories=categories, portfolio_items=featured_portfolio,
                     testimonials=featured_testimonials, services=featured_services)


@app.route('/products')
def products():
    cat_id = request.args.get('category')
    sort = request.args.get('sort', 'newest')
    search = request.args.get('search')

    filtered = [p for p in all_products if p['is_active']]
    if cat_id:
        filtered = [p for p in filtered if str(p['category_id']) == cat_id or p['slug'] == cat_id]
    if search:
        filtered = [p for p in filtered if search.lower() in p['name'].lower()]

    if sort == 'price-low':
        filtered.sort(key=lambda p: p['price'])
    elif sort == 'price-high':
        filtered.sort(key=lambda p: p['price'], reverse=True)
    elif sort == 'popular':
        filtered.sort(key=lambda p: p['sale_count'], reverse=True)
    else:
        filtered.sort(key=lambda p: p['id'], reverse=True)

    return render_template('products.html', products=filtered, categories=categories, current_category=cat_id, current_sort=sort)


@app.route('/product/<slug>')
def product_detail(slug):
    product = next((p for p in all_products if p['slug'] == slug), None)
    if not product:
        return "Product not found", 404
    related = [p for p in all_products if p['category_id'] == product['category_id'] and p['id'] != product['id']][:4]
    product_reviews = [r for r in reviews if r['product_id'] == product['id'] and r['is_approved']]
    return render_template('product_detail.html', product=product, related=related, reviews=product_reviews)


@app.route('/portfolio')
def portfolio():
    cat = request.args.get('category')
    if cat:
        items = [p for p in portfolio_items if p['category'] == cat]
    else:
        items = portfolio_items
    cats = list(set(p['category'] for p in portfolio_items))
    return render_template('portfolio.html', portfolio_items=items, categories=cats, current_category=cat)


@app.route('/portfolio/<slug>')
def portfolio_detail(slug):
    item = next((p for p in portfolio_items if p['slug'] == slug), None)
    if not item:
        return "Portfolio item not found", 404
    related = [p for p in portfolio_items if p['category'] == item['category'] and p['id'] != item['id']][:4]
    return render_template('portfolio_detail.html', item=item, related=related)


@app.route('/cart')
def cart():
    return render_template('cart.html', cart_items=[], subtotal=0)


@app.route('/api/cart/add', methods=['POST'])
def add_to_cart():
    data = request.get_json()
    pid = str(data.get('product_id'))
    qty = data.get('quantity', 1)
    cart = session.get('cart', {})
    cart[pid] = cart.get(pid, 0) + qty
    session['cart'] = cart
    return jsonify({'success': True, 'message': 'Added to cart', 'cart_count': get_cart_count()})


@app.route('/api/cart/remove', methods=['POST'])
def remove_from_cart():
    data = request.get_json()
    cart_id = str(data.get('cart_id'))
    cart = session.get('cart', {})
    cart.pop(cart_id, None)
    session['cart'] = cart
    return jsonify({'success': True, 'cart_count': get_cart_count()})


@app.route('/api/cart/update', methods=['POST'])
def update_cart():
    data = request.get_json()
    cart_id = str(data.get('cart_id'))
    quantity = data.get('quantity', 1)
    cart = session.get('cart', {})
    cart[cart_id] = quantity
    session['cart'] = cart
    return jsonify({'success': True, 'cart_count': get_cart_count()})


@app.route('/api/search')
def search():
    q = request.args.get('q', '')
    if len(q) < 2:
        return jsonify({'products': []})
    results = [{'id': p['id'], 'name': p['name'], 'slug': p['slug'], 'price': p['price'], 'thumbnail': p['thumbnail']} for p in all_products if q.lower() in p['name'].lower()]
    return jsonify(results[:5])


@app.route('/api/products')
def api_products():
    pid = request.args.get('id')
    if pid:
        product = next((p for p in all_products if str(p['id']) == pid), None)
        if product:
            return jsonify(product)
    return jsonify({}), 404


@app.route('/api/wishlist/add', methods=['POST'])
def add_to_wishlist():
    return jsonify({'success': True, 'action': 'added'})


@app.route('/api/coupon/apply', methods=['POST'])
def apply_coupon():
    return jsonify({'valid': True, 'discount': 10})


@app.route('/api/review/helpful', methods=['POST'])
def review_helpful():
    return jsonify({'success': True})


@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    return render_template('checkout.html', cart_items=[], addresses=[], subtotal=0)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        flash('Login is disabled. This is a static demo.', 'info')
        return redirect(url_for('index'))
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        flash('Registration is disabled. This is a static demo.', 'info')
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/logout')
def logout():
    return redirect(url_for('index'))


@app.route('/account')
def account():
    return render_template('account.html', orders=[], wishlist_items=[])


@app.route('/account/orders')
def my_orders():
    return render_template('my_orders.html', orders=[])


@app.route('/order/<int:order_id>')
def order_detail(order_id):
    return "Order not found", 404


@app.route('/account/wishlist')
def my_wishlist():
    return render_template('my_wishlist.html', wishlist_items=[])


@app.route('/account/addresses', methods=['GET', 'POST'])
def my_addresses():
    return render_template('my_addresses.html', addresses=[])


@app.route('/account/profile', methods=['GET', 'POST'])
def profile():
    return render_template('profile.html', user={})


@app.route('/order/success/<int:order_id>')
def order_success(order_id):
    return render_template('order_success.html', order={'order_number': 'N/A', 'total_amount': 0, 'payment_method': 'demo'})


@app.route('/product/<int:product_id>/review', methods=['POST'])
def add_review(product_id):
    flash('Review submission is disabled in demo mode.', 'info')
    return redirect(url_for('index'))


@app.route('/subscribe', methods=['POST'])
def subscribe():
    flash('Thank you for subscribing!', 'success')
    return redirect(url_for('index'))


@app.route('/book-appointment', methods=['GET', 'POST'])
def book_appointment():
    if request.method == 'POST':
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('index'))
    active_services = [s for s in services if s['is_active']]
    return render_template('book_appointment.html', services=active_services)


@app.route('/about')
def about():
    return render_template('about.html', testimonials=testimonials)


@app.route('/services', endpoint='services')
def services_page():
    active_services = [s for s in services if s['is_active']]
    return render_template('services.html', services=active_services)


@app.route('/blog')
def blog():
    page = int(request.args.get('page', 1))
    limit = 9
    offset = (page - 1) * limit
    cat = request.args.get('category')
    if cat:
        posts = [p for p in blog_posts if p['is_published'] and p['category'] == cat]
    else:
        posts = [p for p in blog_posts if p['is_published']]
    total = len(posts)
    pages = (total + limit - 1) // limit
    page_posts = posts[offset:offset + limit]
    cats = list(set(p['category'] for p in blog_posts))
    return render_template('blog.html', posts=page_posts, page=page, pages=pages,
                         has_prev=page > 1, has_next=page < pages,
                         prev_num=page - 1, next_num=page + 1, categories=cats)


@app.route('/blog/<slug>')
def blog_detail(slug):
    post = next((p for p in blog_posts if p['slug'] == slug), None)
    if not post:
        return "Post not found", 404
    related = [p for p in blog_posts if p['category'] == post['category'] and p['id'] != post['id']][:3]
    return render_template('blog_detail.html', post=post, related=related)


@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        flash(f'Thank you, {request.form.get("name")}! We received your message.', 'success')
        return redirect(url_for('contact'))
    return render_template('contact.html')


@app.route('/faqs', endpoint='faqs')
def faqs_page():
    cat = request.args.get('category')
    if cat:
        filtered = [f for f in faqs if f['is_active'] and f['category'] == cat]
    else:
        filtered = [f for f in faqs if f['is_active']]
    cats = list(set(f['category'] for f in faqs))
    return render_template('faqs.html', faqs=filtered, categories=cats)


@app.route('/admin')
def admin_dashboard():
    return render_template('admin/dashboard.html', total_users=0, total_products=len(all_products),
                         total_orders=0, total_revenue=0, recent_orders=[], recent_users=[], low_stock_products=[])


@app.route('/admin/products')
def admin_products():
    return render_template('admin/products.html', products=all_products, categories=categories, current_status=None)


@app.route('/admin/product/add', methods=['GET', 'POST'])
def admin_add_product():
    if request.method == 'POST':
        flash('Product management is disabled in demo mode.', 'info')
        return redirect(url_for('admin_products'))
    return render_template('admin/add_product.html', categories=categories)


@app.route('/admin/product/edit/<int:id>', methods=['GET', 'POST'])
def admin_edit_product(id):
    product = next((p for p in all_products if p['id'] == id), None)
    if request.method == 'POST':
        flash('Product management is disabled in demo mode.', 'info')
        return redirect(url_for('admin_products'))
    return render_template('admin/edit_product.html', product=product, categories=categories)


@app.route('/admin/product/delete/<int:id>')
def admin_delete_product(id):
    flash('Product management is disabled in demo mode.', 'info')
    return redirect(url_for('admin_products'))


@app.route('/admin/orders')
def admin_orders():
    return "Admin Orders - Coming Soon", 501


@app.route('/admin/order/<int:id>')
def admin_order_detail(id):
    return "Admin Order Detail - Coming Soon", 501


@app.route('/admin/categories', methods=['GET', 'POST'])
def admin_categories():
    return "Admin Categories - Coming Soon", 501


@app.route('/admin/coupons', methods=['GET', 'POST'])
def admin_coupons():
    return "Admin Coupons - Coming Soon", 501


@app.route('/admin/portfolio')
def admin_portfolio():
    return "Admin Portfolio - Coming Soon", 501


@app.route('/admin/portfolio/add', methods=['GET', 'POST'])
def admin_add_portfolio():
    return "Admin Add Portfolio - Coming Soon", 501


@app.route('/admin/services')
def admin_services():
    return "Admin Services - Coming Soon", 501


@app.route('/admin/sliders')
def admin_sliders():
    return "Admin Sliders - Coming Soon", 501


@app.route('/admin/users')
def admin_users():
    return "Admin Users - Coming Soon", 501


@app.route('/admin/blog')
def admin_blog():
    return "Admin Blog - Coming Soon", 501


@app.route('/admin/testimonials')
def admin_testimonials():
    return "Admin Testimonials - Coming Soon", 501


@app.route('/admin/appointments')
def admin_appointments():
    return "Admin Appointments - Coming Soon", 501


@app.route('/admin/reviews')
def admin_reviews():
    return "Admin Reviews - Coming Soon", 501


@app.route('/admin/subscribers')
def admin_subscribers():
    return "Admin Subscribers - Coming Soon", 501


@app.route('/admin/faqs')
def admin_faqs():
    return "Admin FAQs - Coming Soon", 501


@app.route('/admin/settings')
def admin_settings():
    return "Admin Settings - Coming Soon", 501


@app.route('/shipping-info')
def shipping_info():
    return render_template('info.html', title='Shipping Policy', content='Free shipping on orders above ₹999. Standard delivery 3-5 business days.')


@app.route('/returns')
def returns():
    return render_template('info.html', title='Return Policy', content='Easy 7-day returns on all products. Conditions apply.')


@app.route('/privacy')
def privacy():
    return render_template('info.html', title='Privacy Policy', content='We value your privacy. Your data is protected.')


@app.route('/terms')
def terms():
    return render_template('info.html', title='Terms & Conditions', content='Terms of use for Tarnab Chabara website.')


@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        flash('Password reset link sent to your email', 'success')
        return redirect(url_for('login'))
    return render_template('forgot_password.html')


@app.route('/static/<path:filename>')
def static_files(filename):
    from flask import send_from_directory
    return send_from_directory(app.static_folder, filename)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
