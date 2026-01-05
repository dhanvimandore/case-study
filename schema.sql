
CREATE TABLE companies (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE warehouses (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL,
    name VARCHAR(255) NOT NULL,
    location TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_warehouse_company
        FOREIGN KEY (company_id) REFERENCES companies(id)
);

CREATE INDEX idx_warehouses_company_id ON warehouses(company_id);


CREATE TABLE products (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL,
    name VARCHAR(255) NOT NULL,
    sku VARCHAR(100) NOT NULL UNIQUE,
    price DECIMAL(10,2) NOT NULL,
    product_type VARCHAR(20) DEFAULT 'standard',
    low_stock_threshold INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_product_company
        FOREIGN KEY (company_id) REFERENCES companies(id),
    CONSTRAINT chk_product_type
        CHECK (product_type IN ('standard', 'bundle'))
);

CREATE INDEX idx_products_company_id ON products(company_id);
CREATE INDEX idx_products_sku ON products(sku);


CREATE TABLE inventory (
    id UUID PRIMARY KEY,
    product_id UUID NOT NULL,
    warehouse_id UUID NOT NULL,
    quantity INT NOT NULL CHECK (quantity >= 0),
    CONSTRAINT fk_inventory_product
        FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_inventory_warehouse
        FOREIGN KEY (warehouse_id) REFERENCES warehouses(id),
    CONSTRAINT uq_inventory_product_warehouse
        UNIQUE (product_id, warehouse_id)
);

CREATE INDEX idx_inventory_quantity ON inventory(quantity);


CREATE TABLE inventory_transactions (
    id UUID PRIMARY KEY,
    inventory_id UUID NOT NULL,
    change INT NOT NULL,
    reason VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_inventory_tx_inventory
        FOREIGN KEY (inventory_id) REFERENCES inventory(id)
);

CREATE INDEX idx_inventory_tx_created_at 
ON inventory_transactions(created_at);


CREATE TABLE suppliers (
    id UUID PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    contact_email VARCHAR(255)
);

CREATE TABLE product_suppliers (
    product_id UUID NOT NULL,
    supplier_id UUID NOT NULL,
    lead_time_days INT,
    is_primary BOOLEAN DEFAULT FALSE,
    CONSTRAINT pk_product_suppliers
        PRIMARY KEY (product_id, supplier_id),
    CONSTRAINT fk_ps_product
        FOREIGN KEY (product_id) REFERENCES products(id),
    CONSTRAINT fk_ps_supplier
        FOREIGN KEY (supplier_id) REFERENCES suppliers(id)
);

CREATE INDEX idx_product_suppliers_primary 
ON product_suppliers(is_primary);


CREATE TABLE product_bundles (
    bundle_id UUID NOT NULL,
    component_product_id UUID NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    CONSTRAINT pk_product_bundles
        PRIMARY KEY (bundle_id, component_product_id),
    CONSTRAINT fk_bundle_product
        FOREIGN KEY (bundle_id) REFERENCES products(id),
    CONSTRAINT fk_component_product
        FOREIGN KEY (component_product_id) REFERENCES products(id)
);


-- Company
INSERT INTO companies (id, name)
VALUES ('11111111-1111-1111-1111-111111111111', 'Demo Company');

-- Warehouse
INSERT INTO warehouses (id, name, company_id)
VALUES ('22222222-2222-2222-2222-222222222222',
        'Main Warehouse',
        '11111111-1111-1111-1111-111111111111');

-- Product
INSERT INTO products (id, name, sku, price, low_stock_threshold, company_id)
VALUES ('33333333-3333-3333-3333-333333333333',
        'Widget A',
        'WID-001',
        100.00,
        20,
        '11111111-1111-1111-1111-111111111111');

-- Inventory
INSERT INTO inventory (id, product_id, warehouse_id, quantity)
VALUES ('44444444-4444-4444-4444-444444444444',
        '33333333-3333-3333-3333-333333333333',
        '22222222-2222-2222-2222-222222222222',
        5);
