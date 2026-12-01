--What is our total revenue?

SELECT SUM(unit_price * quantity)
AS total_revenue
FROM order_items;

--How many orders are placed each month?

SELECT SUM(unit_price * quantity) AS monthly_revenue,
    EXTRACT(YEAR FROM order_date) AS year,
    EXTRACT(MONTH FROM order_date) AS month   
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id
GROUP BY
    EXTRACT(YEAR FROM order_date),
    EXTRACT(MONTH FROM order_date)
ORDER BY 
    year,
    month;

--What is our average order value?

SELECT SUM(unit_price * quantity) / COUNT(DISTINCT order_id)
AS AOV
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id

--Which products generate the most revenue?

SELECT product_id, SUM(unit_price * quantity) AS item_total
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id
GROUP BY
    product_id
ORDER BY
    item_total DESC;


--Which product categories are most profitable?

SELECT
    products.category AS product_category,
    SUM((order_items.unit_price - products.cost) * order_items.quantity) AS product_category_total
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id
INNER JOIN products
    ON order_items.product_id = products.product_id
GROUP BY
    products.category
ORDER BY
    product_category_total DESC;


--Who are our highest-value customers?

SELECT
    customers.customer_id,
    SUM(order_items.unit_price * order_items.quantity) AS customer_total
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id
INNER JOIN customers
    ON orders.customer_id = customers.customer_id
GROUP BY
    customers.customer_id
ORDER BY
    customer_total DESC;

--How many customers make repeat purchases?

SELECT
    COUNT(*) AS repeat_customers
FROM (
    SELECT
        customer_id,
        COUNT(order_id) AS total_orders
    FROM orders
    GROUP BY
        customer_id
    HAVING
        COUNT(order_id) > 1
) AS customer_orders;


--How is revenue changing over time?

SELECT
    DATE_TRUNC('month', orders.order_date) AS month,
    SUM(order_items.unit_price * order_items.quantity) AS monthly_revenue
FROM orders
INNER JOIN order_items
    ON orders.order_id = order_items.order_id
GROUP BY
    DATE_TRUNC('month', orders.order_date)
ORDER BY
    month;


--Which products have the highest profit margins?

SELECT
    products.product_id,
    products.name,
    ROUND(
        (
            (products.price - products.cost)
            / products.price
        ) * 100, 2
    ) AS profit_margin_percentage
FROM products
WHERE
    products.price > 0
ORDER BY
    profit_margin_percentage DESC
LIMIT 10;

--What percentage of revenue comes from each category?

SELECT
    products.category,
    SUM(order_items.unit_price * order_items.quantity) AS category_revenue,
    ROUND(
        SUM(order_items.unit_price * order_items.quantity) * 100.0
        / SUM(SUM(order_items.unit_price * order_items.quantity)) OVER (),
        2
    ) AS revenue_percentage
FROM order_items
INNER JOIN products
    ON order_items.product_id = products.product_id
GROUP BY
    products.category
ORDER BY
    revenue_percentage DESC;

