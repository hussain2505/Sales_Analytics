-- =====================================================================
-- Sales Analytics and Visualization System - Database Schema
-- Import this file via phpMyAdmin (XAMPP) or:
--   mysql -u root -p < schema.sql
-- =====================================================================

CREATE DATABASE IF NOT EXISTS sales_analytics
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE sales_analytics;

-- ---------------------------------------------------------------------
-- users  (Login Module)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- customers  (Customer Module)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    phone VARCHAR(20),
    address VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- products  (Product Module)
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category VARCHAR(50),
    price DECIMAL(10,2) NOT NULL DEFAULT 0,
    stock INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ---------------------------------------------------------------------
-- sales  (Sales Module)
-- ON DELETE RESTRICT: a customer/product with sales history can't be
-- deleted by accident -- this keeps sales records intact.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS sales (
    sale_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    total DECIMAL(12,2) NOT NULL,
    sale_date DATE NOT NULL,
    payment_method VARCHAR(30) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_sales_customer FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id) ON DELETE RESTRICT,
    CONSTRAINT fk_sales_product FOREIGN KEY (product_id)
        REFERENCES products(product_id) ON DELETE RESTRICT,
    INDEX idx_sale_date (sale_date)
) ENGINE=InnoDB;

-- =====================================================================
-- Seed data
-- =====================================================================

-- Default admin login -> username: admin | password: admin123
-- (Change this password immediately after first login via "Change Password")
INSERT INTO users (username, password, role) VALUES
('admin', 'scrypt:32768:8:1$1qCttAnSnweVcDei$4206c7d40818e809fdef8c8fc6c8264f679e140ae8faab606dc36ce2587593b2806c870fcb5b5baa3a7020dca2b2c6e03685e9f26f083638a7fa9a7d7b5f7253', 'admin')
ON DUPLICATE KEY UPDATE username = username;

-- Sample products
INSERT INTO products (product_name, category, price, stock) VALUES
('Laptop', 'Electronics', 55000.00, 25),
('Smartphone', 'Electronics', 22000.00, 40),
('Wireless Mouse', 'Accessories', 599.00, 120),
('Mechanical Keyboard', 'Accessories', 2499.00, 60),
('Office Chair', 'Furniture', 7499.00, 15),
('Study Table', 'Furniture', 5999.00, 8),
('Running Shoes', 'Footwear', 3299.00, 50),
('Backpack', 'Accessories', 1799.00, 35),
('LED Monitor', 'Electronics', 9999.00, 18),
('Bluetooth Speaker', 'Electronics', 1999.00, 6)
ON DUPLICATE KEY UPDATE product_name = product_name;

-- Sample customers
INSERT INTO customers (name, email, phone, address) VALUES
('Ravi Kumar', 'ravi.kumar@example.com', '9876543210', 'Hyderabad, Telangana'),
('Sneha Reddy', 'sneha.reddy@example.com', '9876501234', 'Secunderabad, Telangana'),
('Arjun Mehta', 'arjun.mehta@example.com', '9123456780', 'Bengaluru, Karnataka'),
('Priya Sharma', 'priya.sharma@example.com', '9012345678', 'Vijayawada, Andhra Pradesh'),
('Karan Singh', 'karan.singh@example.com', '9988776655', 'Warangal, Telangana')
ON DUPLICATE KEY UPDATE name = name;

-- Sample sales (uses CURDATE() so the dashboard has data immediately)
INSERT INTO sales (customer_id, product_id, quantity, price, total, sale_date, payment_method) VALUES
(1, 1, 1, 55000.00, 55000.00, CURDATE(), 'UPI'),
(2, 3, 2, 599.00, 1198.00, CURDATE(), 'Cash'),
(3, 2, 1, 22000.00, 22000.00, CURDATE() - INTERVAL 1 DAY, 'Card'),
(4, 7, 1, 3299.00, 3299.00, CURDATE() - INTERVAL 3 DAY, 'UPI'),
(5, 9, 1, 9999.00, 9999.00, CURDATE() - INTERVAL 5 DAY, 'Net Banking'),
(1, 4, 2, 2499.00, 4998.00, CURDATE() - INTERVAL 10 DAY, 'Card'),
(2, 5, 1, 7499.00, 7499.00, CURDATE() - INTERVAL 20 DAY, 'Cash'),
(3, 8, 3, 1799.00, 5397.00, CURDATE() - INTERVAL 25 DAY, 'UPI');
