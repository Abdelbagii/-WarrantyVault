"""
WarrantyVault — Digital Warranty & Product Service Tracker
Main Flask application
"""

import os
import sqlite3
import uuid
from datetime import datetime, date, timedelta
from flask import (
    Flask, render_template, request, redirect,
    url_for, jsonify, send_from_directory
)
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['SECRET_KEY'] = 'warrantyvault-secret-2025'

# ── File upload config ──────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
ALLOWED_EXT   = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf'}
MAX_MB        = 10
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_MB * 1024 * 1024

DATABASE = os.path.join(BASE_DIR, 'warrantyvault.db')


# ═══════════════════════════════════════
#  DATABASE
# ═══════════════════════════════════════

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            name             TEXT    NOT NULL,
            brand            TEXT    NOT NULL,
            category         TEXT    NOT NULL,
            serial_number    TEXT,
            purchase_date    TEXT    NOT NULL,
            warranty_expiry  TEXT    NOT NULL,
            store_name       TEXT,
            receipt_filename TEXT,
            notes            TEXT,
            created_at       TEXT    DEFAULT (datetime('now'))
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS repairs (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id      INTEGER NOT NULL,
            service_date    TEXT    NOT NULL,
            service_center  TEXT    NOT NULL,
            issue           TEXT    NOT NULL,
            cost            REAL    DEFAULT 0,
            status          TEXT    NOT NULL DEFAULT 'Pending',
            notes           TEXT,
            created_at      TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    ''')

    conn.commit()
    conn.close()


# ═══════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXT


def warranty_status(expiry_str):
    """
    Returns one of: 'Active', 'Expiring Soon', 'Expired'
    'Expiring Soon' = expires within the next 30 days.
    """
    try:
        expiry = date.fromisoformat(expiry_str)
    except (ValueError, TypeError):
        return 'Unknown'
    today = date.today()
    if expiry < today:
        return 'Expired'
    if expiry <= today + timedelta(days=30):
        return 'Expiring Soon'
    return 'Active'


def days_until_expiry(expiry_str):
    try:
        expiry = date.fromisoformat(expiry_str)
        delta  = (expiry - date.today()).days
        return delta
    except (ValueError, TypeError):
        return None


def enrich_product(row):
    """Convert a DB row to a plain dict and add computed fields."""
    d = dict(row)
    d['status']  = warranty_status(d['warranty_expiry'])
    d['days_left'] = days_until_expiry(d['warranty_expiry'])
    return d


# ═══════════════════════════════════════
#  ROUTES — DASHBOARD
# ═══════════════════════════════════════

@app.route('/')
def dashboard():
    conn = get_db()

    products = [enrich_product(r) for r in
                conn.execute('SELECT * FROM products ORDER BY warranty_expiry ASC').fetchall()]

    total_products   = len(products)
    active_count     = sum(1 for p in products if p['status'] == 'Active')
    expiring_count   = sum(1 for p in products if p['status'] == 'Expiring Soon')
    expired_count    = sum(1 for p in products if p['status'] == 'Expired')
    total_repairs    = conn.execute('SELECT COUNT(*) FROM repairs').fetchone()[0]

    # Products expiring within 30 days (not already expired)
    expiring_soon = [p for p in products if p['status'] == 'Expiring Soon']

    conn.close()
    return render_template('dashboard.html',
        total_products=total_products,
        active_count=active_count,
        expiring_count=expiring_count,
        expired_count=expired_count,
        total_repairs=total_repairs,
        expiring_soon=expiring_soon,
    )


# ═══════════════════════════════════════
#  ROUTES — PRODUCTS (CRUD)
# ═══════════════════════════════════════

@app.route('/products')
def products_list():
    q      = request.args.get('q', '').strip()
    status = request.args.get('status', '').strip()

    conn  = get_db()
    query = 'SELECT * FROM products WHERE 1=1'
    params = []

    if q:
        query  += ' AND (name LIKE ? OR brand LIKE ? OR category LIKE ?)'
        like = f'%{q}%'
        params += [like, like, like]

    query += ' ORDER BY warranty_expiry ASC'
    rows   = conn.execute(query, params).fetchall()
    conn.close()

    products = [enrich_product(r) for r in rows]

    if status:
        products = [p for p in products if p['status'] == status]

    return render_template('products.html',
        products=products, q=q, status=status)


@app.route('/products/new', methods=['GET', 'POST'])
def product_create():
    if request.method == 'POST':
        f    = request.files.get('receipt')
        fname = None
        if f and f.filename and allowed_file(f.filename):
            ext   = f.filename.rsplit('.', 1)[1].lower()
            fname = f'{uuid.uuid4().hex}.{ext}'
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))

        conn = get_db()
        conn.execute('''
            INSERT INTO products
              (name, brand, category, serial_number, purchase_date,
               warranty_expiry, store_name, receipt_filename, notes)
            VALUES (?,?,?,?,?,?,?,?,?)
        ''', (
            request.form['name'],
            request.form['brand'],
            request.form['category'],
            request.form.get('serial_number', ''),
            request.form['purchase_date'],
            request.form['warranty_expiry'],
            request.form.get('store_name', ''),
            fname,
            request.form.get('notes', ''),
        ))
        conn.commit()
        conn.close()
        return redirect(url_for('products_list'))

    return render_template('product_form.html', product=None, action='Add')


@app.route('/products/<int:pid>/edit', methods=['GET', 'POST'])
def product_edit(pid):
    conn    = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if not product:
        conn.close()
        return 'Product not found', 404

    if request.method == 'POST':
        f     = request.files.get('receipt')
        fname = product['receipt_filename']   # keep existing by default

        if f and f.filename and allowed_file(f.filename):
            # Delete old file if present
            if fname:
                old = os.path.join(app.config['UPLOAD_FOLDER'], fname)
                if os.path.exists(old):
                    os.remove(old)
            ext   = f.filename.rsplit('.', 1)[1].lower()
            fname = f'{uuid.uuid4().hex}.{ext}'
            f.save(os.path.join(app.config['UPLOAD_FOLDER'], fname))

        conn.execute('''
            UPDATE products
            SET name=?, brand=?, category=?, serial_number=?,
                purchase_date=?, warranty_expiry=?, store_name=?,
                receipt_filename=?, notes=?
            WHERE id=?
        ''', (
            request.form['name'],
            request.form['brand'],
            request.form['category'],
            request.form.get('serial_number', ''),
            request.form['purchase_date'],
            request.form['warranty_expiry'],
            request.form.get('store_name', ''),
            fname,
            request.form.get('notes', ''),
            pid,
        ))
        conn.commit()
        conn.close()
        return redirect(url_for('products_list'))

    conn.close()
    return render_template('product_form.html',
                           product=dict(product), action='Edit')


@app.route('/products/<int:pid>/delete', methods=['POST'])
def product_delete(pid):
    conn = get_db()
    row  = conn.execute('SELECT receipt_filename FROM products WHERE id=?', (pid,)).fetchone()
    if row and row['receipt_filename']:
        path = os.path.join(app.config['UPLOAD_FOLDER'], row['receipt_filename'])
        if os.path.exists(path):
            os.remove(path)
    conn.execute('DELETE FROM products WHERE id=?', (pid,))
    conn.commit()
    conn.close()
    return redirect(url_for('products_list'))


@app.route('/products/<int:pid>')
def product_detail(pid):
    conn    = get_db()
    product = conn.execute('SELECT * FROM products WHERE id=?', (pid,)).fetchone()
    if not product:
        conn.close()
        return 'Product not found', 404

    repairs = conn.execute(
        'SELECT * FROM repairs WHERE product_id=? ORDER BY service_date DESC', (pid,)
    ).fetchall()
    conn.close()

    return render_template('product_detail.html',
        product=enrich_product(product),
        repairs=[dict(r) for r in repairs],
    )


# ═══════════════════════════════════════
#  ROUTES — RECEIPT FILE SERVING
# ═══════════════════════════════════════

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)


# ═══════════════════════════════════════
#  ROUTES — REPAIRS (CRUD)
# ═══════════════════════════════════════

@app.route('/products/<int:pid>/repairs/add', methods=['POST'])
def repair_add(pid):
    conn = get_db()
    conn.execute('''
        INSERT INTO repairs
          (product_id, service_date, service_center, issue, cost, status, notes)
        VALUES (?,?,?,?,?,?,?)
    ''', (
        pid,
        request.form['service_date'],
        request.form['service_center'],
        request.form['issue'],
        float(request.form.get('cost') or 0),
        request.form.get('status', 'Pending'),
        request.form.get('notes', ''),
    ))
    conn.commit()
    conn.close()
    return redirect(url_for('product_detail', pid=pid))


@app.route('/repairs/<int:rid>/edit', methods=['GET', 'POST'])
def repair_edit(rid):
    conn   = get_db()
    repair = conn.execute('SELECT * FROM repairs WHERE id=?', (rid,)).fetchone()
    if not repair:
        conn.close()
        return 'Repair record not found', 404

    if request.method == 'POST':
        conn.execute('''
            UPDATE repairs
            SET service_date=?, service_center=?, issue=?,
                cost=?, status=?, notes=?
            WHERE id=?
        ''', (
            request.form['service_date'],
            request.form['service_center'],
            request.form['issue'],
            float(request.form.get('cost') or 0),
            request.form.get('status', 'Pending'),
            request.form.get('notes', ''),
            rid,
        ))
        conn.commit()
        pid = repair['product_id']
        conn.close()
        return redirect(url_for('product_detail', pid=pid))

    conn.close()
    return render_template('repair_form.html', repair=dict(repair))


@app.route('/repairs/<int:rid>/delete', methods=['POST'])
def repair_delete(rid):
    conn = get_db()
    row  = conn.execute('SELECT product_id FROM repairs WHERE id=?', (rid,)).fetchone()
    pid  = row['product_id'] if row else None
    conn.execute('DELETE FROM repairs WHERE id=?', (rid,))
    conn.commit()
    conn.close()
    return redirect(url_for('product_detail', pid=pid)) if pid else redirect(url_for('products_list'))


# ═══════════════════════════════════════
#  API — STATS (JSON, used by dashboard)
# ═══════════════════════════════════════

@app.route('/api/stats')
def api_stats():
    conn = get_db()
    products = [enrich_product(r) for r in
                conn.execute('SELECT * FROM products').fetchall()]
    conn.close()
    return jsonify({
        'total':    len(products),
        'active':   sum(1 for p in products if p['status'] == 'Active'),
        'expiring': sum(1 for p in products if p['status'] == 'Expiring Soon'),
        'expired':  sum(1 for p in products if p['status'] == 'Expired'),
    })


# ═══════════════════════════════════════
#  ENTRY POINT
# ═══════════════════════════════════════

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    print('✓ WarrantyVault database ready')
    print('✓ Starting on http://127.0.0.1:5000')
    app.run(debug=True)
