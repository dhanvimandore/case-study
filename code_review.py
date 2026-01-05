from decimal import Decimal
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
def create_product():
    data = request.json

    # ---- Basic validation ----
    required_fields = ['name', 'sku', 'price']
    for field in required_fields:
        if field not in data:
            return {"error": f"{field} is required"}, 400

    try:
        price = Decimal(str(data['price']))
        if price < 0:
            raise ValueError
    except:
        return {"error": "Invalid price"}, 400

    initial_quantity = data.get('initial_quantity', 0)
    if initial_quantity < 0:
        return {"error": "Initial quantity cannot be negative"}, 400

    try:
        # ---- Transaction ----
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=price,
            company_id=data['company_id']  # assumed multi-tenant
        )

        db.session.add(product)
        db.session.flush()  # get product.id without commit

        if 'warehouse_id' in data:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data['warehouse_id'],
                quantity=initial_quantity
            )
            db.session.add(inventory)

        db.session.commit()

        return {
            "message": "Product created successfully",
            "product_id": product.id
        }, 201

    except IntegrityError:
        db.session.rollback()
        return {"error": "SKU already exists"}, 409

    except Exception as e:
        db.session.rollback()
        return {"error": "Internal server error"}, 500

