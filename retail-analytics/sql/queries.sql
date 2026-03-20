-- Total revenue
SELECT SUM(revenue) AS total_revenue FROM orders;

-- Top 10 customers by total revenue
SELECT customer_id, SUM(revenue) AS total_spent
FROM orders
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 10;

-- Monthly revenue trend
SELECT DATE_FORMAT(order_date, '%Y-%m') AS order_month, SUM(revenue) AS monthly_revenue
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- Top 10 products by total revenue
SELECT product_id, SUM(revenue) AS product_revenue
FROM orders
GROUP BY product_id
ORDER BY product_revenue DESC
LIMIT 10;

-- Average order value
SELECT AVG(revenue) AS avg_order_value FROM orders;
