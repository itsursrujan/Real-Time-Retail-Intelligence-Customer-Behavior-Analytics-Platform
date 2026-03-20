-- Use existing 'retail' database
-- Ensure this is run in MySQL Workbench or passed to the MySQL client
USE retail;

DROP TABLE IF EXISTS orders;

CREATE TABLE orders (
    order_id INT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    order_date DATETIME NOT NULL,
    revenue DECIMAL(12, 2) NOT NULL,
    INDEX (customer_id),
    INDEX (product_id),
    INDEX (order_date)
);

-- #Real-Time Retail Intelligence & Customer Behavior Analytics Platform\retail-analytics\sql\schema.sql