from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID
import uuid

db = SQLAlchemy()

class Company(db.Model):
    __tablename__ = 'companies'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)


class Warehouse(db.Model):
    __tablename__ = 'warehouses'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)
    company_id = db.Column(UUID(as_uuid=True), db.ForeignKey('companies.id'))


class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)
    sku = db.Column(db.String(100), unique=True, nullable=False)
    price = db.Column(db.Numeric(10,2), nullable=False)
    low_stock_threshold = db.Column(db.Integer, default=0)


class Inventory(db.Model):
    __tablename__ = 'inventory'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    product_id = db.Column(UUID(as_uuid=True), db.ForeignKey('products.id'))
    warehouse_id = db.Column(UUID(as_uuid=True), db.ForeignKey('warehouses.id'))
    quantity = db.Column(db.Integer, nullable=False)

    product = db.relationship('Product')
    warehouse = db.relationship('Warehouse')


