-- SQLite 3 SQL practice. Every exercise starts from this same dataset.
-- customers 1:N orders; orders 1:N order_items; products 1:N order_items.
-- Revenue = SUM(quantity * unit_price) for status = 'paid' only.
-- unit_price is the historical sale price; products.price is the current price.
PRAGMA foreign_keys = ON;
CREATE TABLE customers (
  customer_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  email TEXT NOT NULL, city TEXT NOT NULL
);
CREATE TABLE products (
  product_id INTEGER PRIMARY KEY, name TEXT NOT NULL,
  category TEXT NOT NULL, price NUMERIC NOT NULL CHECK(price >= 0)
);
CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
  ordered_at TEXT NOT NULL, -- ISO date YYYY-MM-DD
  status TEXT NOT NULL CHECK(status IN ('paid', 'pending', 'cancelled'))
);
CREATE TABLE order_items (
  order_id INTEGER NOT NULL REFERENCES orders(order_id),
  product_id INTEGER NOT NULL REFERENCES products(product_id),
  quantity INTEGER NOT NULL CHECK(quantity > 0),
  unit_price NUMERIC NOT NULL CHECK(unit_price >= 0),
  PRIMARY KEY(order_id, product_id)
);
INSERT INTO customers VALUES
 (1,'An','an@example.test','Hanoi'),
 (2,'Binh','binh@example.test','Danang'),
 (3,'Chi','chi@example.test','Hanoi'),
 (4,'Dung','dung@example.test','Hue'),
 (5,'Em','an@example.test','Danang'),
 (6,'Giang','giang@example.test','Hue');
INSERT INTO products VALUES
 (1,'Keyboard','Electronics',50), (2,'Mouse','Electronics',25),
 (3,'Notebook','Stationery',5), (4,'Pen','Stationery',2),
 (5,'Monitor','Electronics',200), (6,'Desk','Furniture',150);
INSERT INTO orders VALUES
 (101,1,'2026-01-05','paid'), (102,2,'2026-01-10','paid'),
 (103,1,'2026-02-01','paid'), (104,3,'2026-02-03','cancelled'),
 (105,2,'2026-02-15','pending'), (106,4,'2026-02-20','paid'),
 (107,3,'2026-03-01','paid'), (108,1,'2026-03-10','paid'),
 (109,5,'2026-03-15','pending'), (110,4,'2026-03-20','paid');
INSERT INTO order_items VALUES
 (101,1,1,45),(101,2,2,25),(102,3,10,5),(102,4,5,2),
 (103,5,1,180),(103,2,1,25),(104,1,2,50),(105,5,1,200),
 (106,3,4,5),(107,1,1,50),(107,3,2,5),(108,2,2,20),
 (109,4,10,2),(110,3,8,5);
