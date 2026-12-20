-- 只操作本作業專用資料庫，不刪除既有資料庫。
CREATE DATABASE IF NOT EXISTS sales_analysis CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE sales_analysis;
CREATE TABLE IF NOT EXISTS sales (
 sale_id INT PRIMARY KEY,
 sale_date DATE NOT NULL,
 product_id INT NOT NULL,
 product_name VARCHAR(100) NOT NULL,
 category VARCHAR(100) NOT NULL,
 channel VARCHAR(100) NOT NULL,
 unit_price INT NOT NULL CHECK (unit_price >= 0),
 quantity INT NOT NULL CHECK (quantity >= 0),
 returned_quantity INT NOT NULL,
 CONSTRAINT chk_returned_quantity CHECK (returned_quantity BETWEEN 0 AND quantity)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
