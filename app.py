from flask import Flask, jsonify, request
from decimal import Decimal
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from models import db, Company, Warehouse, Product, Inventory

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://localhost/stockflow'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# ---------------- Home ----------------
@app.route('/')
def home():
    return {"status": "DB connected"}

# ----------- Test Inventory -----------
@app.route('/test-inventory')
def test_inventory():
    inv = Inventory.query.first()
    if not inv:
        return {"message": "No inventory"}, 404

    return jsonify({
        "inventory_id": str(inv.id),
        "product_id": str(inv.product.id),
        "warehouse_id": str(inv.warehouse.id),
        "quantity": inv.quantity
    })

# ----------- Create Product -----------
@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    for f in ['name', 'sku', 'price', 'company_id']:
        if f not in data:
            return {"error": f"{f} required"}, 400

    if not Company.query.get(data['company_id']):
        return {"error": "Company not found"}, 400

    try:
        price = Decimal(str(data['price']))
    except:
        return {"error": "Invalid price"}, 400

    try:
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price,
            company_id=data['company_id']
        )
        db.session.add(product)
        db.session.commit()
        return {"message": "Product created", "product_id": str(product.id)}, 201
    except IntegrityError:
        db.session.rollback()
        return {"error": "SKU exists"}, 409

# -------- Low Stock Alerts -------------
@app.route('/api/companies/<company_id>/alerts/low-stock')
def low_stock_alert(company_id):
    query = text("""
        SELECT
            p.name AS product_name,p.sku,i.quantity AS current_stock,p.low_stock_threshold AS threshold,
            w.name AS warehouse_name
        FROM inventory i
        JOIN products p ON i.product_id = p.id
        JOIN warehouses w ON i.warehouse_id = w.id
        WHERE w.company_id = :cid
          AND i.quantity < p.low_stock_threshold
    """)

    rows = db.session.execute(query, {"cid": company_id}).mappings().all()

    alerts = [dict(row) for row in rows]   

    return jsonify({
        "alerts": alerts,
        "total_alerts": len(alerts)
    })

if __name__ == '__main__':
    app.run(debug=True)









