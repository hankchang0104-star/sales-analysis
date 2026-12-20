USE sales_analysis;
SELECT COUNT(*) AS records, SUM(quantity) AS quantity,
       SUM(returned_quantity) AS returns,
       SUM(unit_price * (quantity-returned_quantity)) AS netRevenue
FROM sales;
SELECT sale_date, SUM(unit_price * (quantity-returned_quantity)) AS netRevenue
FROM sales GROUP BY sale_date ORDER BY sale_date;
SELECT product_name, SUM(unit_price * (quantity-returned_quantity)) AS netRevenue
FROM sales GROUP BY product_name ORDER BY netRevenue DESC;
SELECT category, SUM(unit_price * (quantity-returned_quantity)) AS netRevenue
FROM sales GROUP BY category ORDER BY netRevenue DESC;
