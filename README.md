# 🛡️ WarrantyVault — Digital Warranty & Product Service Tracker

A clean, modern web app for storing product warranty details, tracking expiry dates, uploading receipts, and logging repair/service history — built with Python Flask and SQLite.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-3.0-lightgrey?style=flat-square)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📦 **Product Management** | Full CRUD — add, view, edit, and delete warranty records |
| 🟢 **Warranty Status** | Auto-calculates Active / Expiring Soon / Expired from today's date |
| ⚠️ **Expiry Alerts** | Dashboard highlights products expiring within 30 days |
| 🧾 **Receipt Upload** | Attach JPG, PNG, or PDF receipts to any product |
| 🔧 **Repair History** | Log service records with cost, status (Pending / Completed / Cancelled), and notes |
| 🔍 **Search & Filter** | Search by name, brand, or category; filter by warranty status |
| 📊 **Dashboard** | Summary cards: total products, active, expiring soon, expired, total repairs |
| 📱 **Responsive UI** | Works on desktop and mobile |

---

## 🖥️ UI Preview

> Deep slate dark theme with amber accents. Status pills glow with live pulse animations.

---

## 🗂️ Project Structure

```
warrantyvault/
├── app.py                   # Flask app — all routes, DB, upload logic
├── warrantyvault.db         # SQLite database (auto-created on first run)
├── requirements.txt         # Python dependencies
├── .gitignore
├── README.md
│
├── templates/               # Jinja2 HTML templates
│   ├── base.html            # Shared sidebar layout
│   ├── dashboard.html       # Summary cards + expiry alerts
│   ├── products.html        # Product grid with search/filter
│   ├── product_form.html    # Add / Edit product form
│   ├── product_detail.html  # Full product info + repair history
│   └── repair_form.html     # Edit repair record
│
├── static/
│   ├── css/style.css        # Full custom stylesheet
│   └── js/app.js            # Sidebar, counters, confirm dialogs
│
└── uploads/                 # Uploaded receipt files (excluded from git)
    └── .gitkeep
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/warrantyvault.git
cd warrantyvault

# 2. (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The SQLite database and uploads folder are created automatically on first run.

---

## 🧪 Testing Every Feature

### 1. Add a Product
- Sidebar → **Add Product**
- Fill in Product Name, Brand, Category, Serial Number, Purchase Date, Warranty Expiry, Store
- Upload a receipt image or PDF (optional)
- Click **Save Product** → redirects to product list

### 2. Warranty Status Logic
| Scenario | Status shown |
|---|---|
| Expiry date is in the future (>30 days) | 🟢 Active |
| Expiry date is within the next 30 days | 🟡 Expiring Soon |
| Expiry date is in the past | 🔴 Expired |

### 3. Dashboard Alerts
- Any product with status **Expiring Soon** appears in the amber alert panel on the dashboard
- The countdown shows exact days remaining

### 4. Search & Filter
- Products page → type in the search box → hit Search
- Use the dropdown to filter by **Active / Expiring Soon / Expired**
- Click **✕ Clear** to reset

### 5. Upload a Receipt
- Add or Edit a product → scroll to Receipt section → click upload zone
- Supports JPG, PNG, GIF, WEBP, PDF (max 10 MB)
- On the product detail page, images render inline; PDFs show a download link

### 6. Add a Repair Record
- Click **View Details** on any product card
- Click **+ Add Record** → fill in date, service center, issue, cost, status
- Record appears in the Service & Repair History table

### 7. Edit / Delete a Repair Record
- In the repair table, click **Edit** → opens edit form
- Click **Del** → confirms and deletes the record

### 8. Delete a Product
- On the product card, click **Delete** → confirm dialog
- The product, its repair records, and its uploaded receipt file are all removed

---

## 🛠️ Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | Flask not installed | Run `pip install -r requirements.txt` |
| `OperationalError: no such table` | DB not initialised | Run `python app.py` (not `flask run`) — `init_db()` runs on startup |
| Port 5000 already in use | Another process on port 5000 | Change to `app.run(port=5001)` in `app.py` |
| Receipt not displaying | Wrong file type or upload failed | Check file is JPG/PNG/PDF and under 10 MB |
| `413 Request Entity Too Large` | File exceeds 10 MB limit | Compress the file or raise `MAX_MB` in `app.py` |
| Styles not loading after changes | Browser cache | Hard-refresh: Ctrl+Shift+R (Windows) / Cmd+Shift+R (Mac) |

---

## 🏗️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3, Flask 3 |
| Database | SQLite (Python built-in `sqlite3`) |
| File uploads | Werkzeug `secure_filename` |
| Frontend | HTML5, CSS3 (custom — no frameworks), Vanilla JS |
| Fonts | Sora + DM Sans + Space Mono (Google Fonts) |

---

## 🔮 Possible Improvements

- [ ] Email reminders before warranty expiry
- [ ] User authentication (multi-user support)
- [ ] Export all warranties as PDF report
- [ ] Barcode / QR scanner for serial numbers
- [ ] Dark/light mode toggle
- [ ] Deploy to Render / Railway / Fly.io

---

## 📄 License

MIT — free to use, modify, and distribute.

---

> Built as a portfolio project. Feedback and contributions welcome!
