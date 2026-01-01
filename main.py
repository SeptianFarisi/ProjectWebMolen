from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, abort
from werkzeug.security import generate_password_hash, check_password_hash
from database_config import get_db_connection
from datetime import datetime

app = Flask(__name__)
app.secret_key = "MOLEN_SENTOSA"

# ---------------- ROUTES ----------------

@app.route('/')
def index():
    return render_template('index.html')

# -------- Register --------
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        alamat = request.form['alamat']

        db = get_db_connection()
        if db:
            cursor = db.cursor()
            try:
                cursor.execute(
                    "INSERT INTO users (username,email,password,alamat) VALUES (%s,%s,%s,%s)",
                    (username,email,password,alamat)
                )
                db.commit()
                flash("Registrasi berhasil!", "success")
                return redirect(url_for('login'))
            except:
                flash("Username/Email sudah terpakai!", "error")
            finally:
                cursor.close()
                db.close()
    return render_template('register.html')

# -------- Login --------
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        db = get_db_connection()
        if not db:
            flash('Gagal koneksi ke database', 'error')
            return redirect(url_for('login'))

        cursor = db.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, username, password, role FROM users WHERE username=%s",
            (username,)
        )
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            print("Login role:", user['role'])

            if user['role'].lower() == 'admin':
                return redirect('/admin')  # ⬅️ INI HARUS JALAN
            return redirect('/')

        flash('Username atau password salah')

    return render_template('login.html')

# -------- Logout --------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# -------- Menu Produk --------
@app.route('/menu')
def menu():
    if session.get('role') == 'admin':
        abort(403)  # admin TIDAK BOLEH akses
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('menu.html', products=products)

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    if session.get('role') == 'admin':
        abort(403)
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM products WHERE id = %s", (product_id,))
    product = cursor.fetchone()

    cursor.close()
    db.close()

    if not product:
        return "Produk tidak ditemukan", 404

    return render_template('product_detail.html', product=product)

# -------- API Produk (untuk JS) --------
@app.route('/api/products')
def api_products():
    if session.get('role') == 'admin':
        abort(403)
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(products)

@app.route('/api/recommendations')
def api_recommendations():
    if session.get('role') == 'admin':
        abort(403)
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT id, name, category, image_url, description, price FROM products LIMIT 5")
    products = cursor.fetchall()
    cursor.close()
    db.close()
    return jsonify(products)

# -------- Cart & Checkout --------
@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect('/login')

    if session.get('role') == 'admin':
        abort(403)  # admin TIDAK BOLEH akses
    cart = session.get('cart', {})
    total = sum(item['price'] * item['qty'] for item in cart.values())
    return render_template('cart.html', cart=cart, total=total)

@app.route('/cart-count')
def cart_count():
    cart = session.get('cart', {})
    total_qty = sum(item['qty'] for item in cart.values())
    return jsonify({'count': total_qty})

@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        flash("Silahkan Login terlebih dahulu", "error")
        return redirect('/login')

    if session.get('role') == 'admin':
        abort(403)  # admin TIDAK BOLEH akses
    data = request.json
    product_id = str(data['id'])

    if 'cart' not in session:
        session['cart'] = {}

    cart = session['cart']

    if product_id in cart:
        cart[product_id]['qty'] += 1
    else:
        cart[product_id] = {
            'name': data['name'],
            'price': data['price'],
            'qty': 1,
            'image': data.get('image')
        }

    session['cart'] = cart
    return jsonify({'status': 'success'})

@app.route('/update-cart', methods=['POST'])
def update_cart():
    if 'user_id' not in session:
        return redirect('/login')

    if session.get('role') == 'admin':
        abort(403)  # admin TIDAK BOLEH akses
    data = request.get_json()
    cart = session.get('cart', {})
    product_id = str(data['id'])
    qty = int(data['qty'])

    if product_id in cart:
        cart[product_id]['qty'] = qty

    session['cart'] = cart

    total = sum(item['price'] * item['qty'] for item in cart.values())

    return jsonify({
        'success': True,
        'total': total
    })

@app.route('/remove-cart', methods=['POST'])
def remove_cart():
    if 'user_id' not in session:
        return redirect('/login')

    if session.get('role') == 'admin':
        abort(403)  # admin TIDAK BOLEH akses
    data = request.get_json()
    product_id = str(data['id'])  # HARUS STRING

    cart = session.get('cart', {})

    if product_id in cart:
        del cart[product_id]
        session['cart'] = cart
        session.modified = True

    return jsonify({'Success': True})

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        return redirect('/login')

    cart = session.get('cart')
    if not cart:
        return redirect('/')

    total = sum(item['price'] * item['qty'] for item in cart.values())

    if request.method == 'POST':
        address = request.form.get('address')
        user_id = session['user_id']

        db = get_db_connection()
        cursor = db.cursor()

        # simpan order
        cursor.execute("""
            INSERT INTO orders (user_id, total, address)
            VALUES (%s, %s, %s)
        """, (user_id, total, address))
        order_id = cursor.lastrowid

        # simpan item
        for pid, item in cart.items():
            cursor.execute("""
                INSERT INTO order_item
                (order_id, product_id, product_name, price, qty)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                order_id,
                pid,
                item['name'],
                item['price'],
                item['qty']
            ))

        db.commit()
        cursor.close()
        db.close()

        session.pop('cart', None)
        return redirect('/cart')

    return render_template('checkout.html', cart=cart, total=total)

# -------- Order History --------
@app.route('/order-history')
def order_history():
    if 'user_id' not in session:
        flash("Silahkan Login terlebih dahulu", "error")
        return redirect('/login')
    if session.get('role') == 'admin':
        abort(403)
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
                   SELECT *
                   FROM orders
                   WHERE user_id = %s
                   ORDER BY order_date DESC
                   """, (session['user_id'],))
    orders = cursor.fetchall()

    cursor.close()
    db.close()
    return render_template('order_history.html', orders=orders)

@app.route('/order-history/all')
def order_history_all():
    if 'user_id' not in session:
        return redirect('/login')
    if session.get('role') == 'admin':
        abort(403)
    user_id = session['user_id']

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            id,
            total,
            status,
            order_date
        FROM orders
        WHERE user_id = %s
        ORDER BY order_date DESC
    """, (user_id,))

    orders = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template('order_history_all.html', orders=orders)

# -------- Admin Dashboard --------
def admin_only():
    if 'role' not in session or session['role'] != 'admin':
        return False
    return True

@app.route('/admin')
def admin_dashboard():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute("""
        SELECT 
            o.id AS order_id,
            u.username,
            o.status,
            o.total,
            p.name,
            od.qty,
            p.image_url
        FROM orders o
        JOIN users u ON o.user_id = u.id
        JOIN order_item od ON o.id = od.order_id
        JOIN products p ON od.product_id = p.id
        WHERE o.status IN ('pending', 'diproses')
        ORDER BY o.id DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()

    orders = {}
    for r in rows:
        oid = r['order_id']
        if oid not in orders:
            orders[oid] = {
                "id": oid,
                "username": r['username'],
                "status": r['status'],
                "total": r['total'],
                "items": []
            }

        orders[oid]["items"].append({
            "name": r['name'],
            "qty": r['qty']
        })

    return render_template("admin.html", orders=orders.values())

@app.route('/update-order/<int:order_id>', methods=['POST'])
def update_order_status(order_id):
    if not admin_only():
        flash("Akses ditolak", "error")
        return redirect('/')

    status = request.form.get('status')

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute(
        "UPDATE orders SET status=%s WHERE id=%s",
        (status, order_id)
    )
    db.commit()
    cursor.close()
    db.close()
    flash(f'Status pesanan {order_id} berhasil diupdate ke {status}', 'success')
    return redirect('/admin')

if __name__ == "__main__":
    app.run()
