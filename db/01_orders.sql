-- Sample orders. Dates are relative to today, so the demo gives the same answers on any day.
CREATE TABLE orders (
  order_id      INT PRIMARY KEY,
  customer_name VARCHAR(100) NOT NULL,
  product_name  VARCHAR(100) NOT NULL,
  category      VARCHAR(50)  NOT NULL,
  is_final_sale BOOLEAN      NOT NULL DEFAULT FALSE,
  order_date    DATE         NOT NULL,
  delivery_date DATE         NULL,
  status        VARCHAR(20)  NOT NULL,
  amount        DECIMAL(8,2) NOT NULL
);

INSERT INTO orders VALUES
(1001, 'Asha',  'Wooden Train Set',    'Toys',            FALSE, CURDATE() - INTERVAL 15 DAY, CURDATE() - INTERVAL 12 DAY, 'DELIVERED',  39.99),
(1002, 'Ravi',  'Plush Teddy Bear',    'Toys',            FALSE, CURDATE() - INTERVAL 45 DAY, CURDATE() - INTERVAL 41 DAY, 'DELIVERED',  24.50),
(1003, 'Meera', 'Remote Control Car',  'Electronic Toys', FALSE, CURDATE() - INTERVAL 24 DAY, CURDATE() - INTERVAL 20 DAY, 'DELIVERED',  59.00),
(1004, 'John',  'Jigsaw Puzzle Bundle','Toys',            TRUE,  CURDATE() - INTERVAL 8 DAY,  CURDATE() - INTERVAL 5 DAY,  'DELIVERED',  15.00),
(1005, 'Sara',  'Building Blocks Kit', 'Toys',            FALSE, CURDATE() - INTERVAL 2 DAY,  NULL,                        'IN_TRANSIT', 44.99);
