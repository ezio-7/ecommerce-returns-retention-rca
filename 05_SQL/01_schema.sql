-- TrendNest Returns & Retention RCA : star schema (SQLite / ANSI-compatible)
-- Fact tables: orders, order_items, returns | Dimensions: customers, products

DROP TABLE IF EXISTS returns;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id         TEXT PRIMARY KEY,
    customer_name       TEXT,
    email               TEXT,
    city                TEXT,
    state               TEXT,
    region              TEXT,
    signup_date         DATE,
    acquisition_channel TEXT,
    age_band            TEXT,
    first_order_date    DATE,
    cohort_month        TEXT          -- YYYY-MM of first valid order
);

CREATE TABLE products (
    product_id    TEXT PRIMARY KEY,
    product_name  TEXT,
    category      TEXT,
    sub_category  TEXT,
    brand         TEXT,
    unit_price    REAL,
    unit_cost     REAL,
    launch_date   DATE
);

CREATE TABLE orders (
    order_id               TEXT PRIMARY KEY,
    customer_id            TEXT REFERENCES customers(customer_id),
    order_date             DATE,
    channel                TEXT,
    payment_method         TEXT,
    coupon_code            TEXT,
    shipping_method        TEXT,
    warehouse              TEXT,
    courier                TEXT,
    promised_delivery_date DATE,
    actual_delivery_date   DATE,
    order_status           TEXT,
    days_late              INTEGER,
    is_late                INTEGER      -- 1 when delivered after promise date
);

CREATE TABLE order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id      TEXT REFERENCES orders(order_id),
    product_id    TEXT REFERENCES products(product_id),
    quantity      INTEGER CHECK (quantity > 0),
    unit_price    REAL,
    discount_pct  REAL,
    gross_sales   REAL,
    net_sales     REAL
);

CREATE TABLE returns (
    return_id              TEXT PRIMARY KEY,
    order_item_id          TEXT REFERENCES order_items(order_item_id),
    order_id               TEXT REFERENCES orders(order_id),
    return_request_date    DATE,
    return_reason          TEXT,
    return_status          TEXT,
    refund_amount          REAL,
    reverse_logistics_cost REAL
);

CREATE INDEX ix_orders_customer ON orders(customer_id);
CREATE INDEX ix_items_order     ON order_items(order_id);
CREATE INDEX ix_items_product   ON order_items(product_id);
CREATE INDEX ix_returns_item    ON returns(order_item_id);
