SELECT COUNT(*) AS orders_total, COUNT(DISTINCT order_id) AS unique_orders, COUNT(*) - COUNT(customer_id) AS missing_customer FROM orders;
