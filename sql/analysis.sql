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
    month

--What is our average order value?

--Which products generate the most revenue?

--Which product categories are most profitable?

--Who are our highest-value customers?

--How many customers make repeat purchases?

--How is revenue changing over time?

--Which products have the highest profit margins?

--What percentage of revenue comes from each category?

