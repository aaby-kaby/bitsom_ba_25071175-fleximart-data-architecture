# Database Schema Documentation

## Entity-Relationship Description

### ENTITY: customers
**Purpose:** Stores customer information.
**Attributes:**
- `customer_id`: Unique identifier (Primary Key, Auto Increment).
- `first_name`: Customer's first name.
- `last_name`: Customer's last name.
- `email`: Customer's email address (Unique).
- `phone`: Customer's phone number.
- `city`: City of residence.
- `registration_date`: Date of registration.

### ENTITY: products
**Purpose:** Stores product details.
**Attributes:**
- `product_id`: Unique identifier (Primary Key, Auto Increment).
- `product_name`: Name of the product.
- `category`: Product category.
- `price`: Unit price of the product.
- `stock_quantity`: Available stock.

### ENTITY: orders
**Purpose:** Stores order headers.
**Attributes:**
- `order_id`: Unique identifier (Primary Key, Auto Increment).
- `customer_id`: Foreign key referencing `customers`.
- `order_date`: Date the order was placed.
- `total_amount`: Total value of the order.
- `status`: Order status (e.g., Completed, Pending).

### ENTITY: order_items
**Purpose:** Stores individual items within an order.
**Attributes:**
- `order_item_id`: Unique identifier (Primary Key, Auto Increment).
- `order_id`: Foreign key referencing `orders`.
- `product_id`: Foreign key referencing `products`.
- `quantity`: Quantity of product ordered.
- `unit_price`: Price per unit at the time of order.
- `subtotal`: Total price for this line item.

## Relationships
- **customers - orders**: One-to-Many (1:M). A customer can place multiple orders, but an order belongs to one customer.
- **orders - order_items**: One-to-Many (1:M). An order can contain multiple items.
- **products - order_items**: One-to-Many (1:M). A product can appear in multiple order items.

## Normalization Explanation

The database design adheres to **Third Normal Form (3NF)**:

1.  **1NF (First Normal Form)**: All columns contain atomic values (no lists or sets), and each record is unique.
2.  **2NF (Second Normal Form)**: All non-key attributes are fully functionally dependent on the primary key. There are no partial dependencies (this is naturally satisfied as all PKs are single columns).
3.  **3NF (Third Normal Form)**: All attributes are functionally dependent only on the primary key, and not on other non-key attributes (no transitive dependencies). For example, customer details are in the `customers` table, not repeated in `orders`. Product details are in `products`, not `order_items`.

## Sample Data Representation

### customers
| customer_id | first_name | last_name | email | phone |
|---|---|---|---|---|
| 1 | Rahul | Sharma | rahul@gmail.com | +91-9876543210 |
| 2 | Priya | Patel | priya@yahoo.com | +91-9988776655 |

### products
| product_id | product_name | category | price | stock_quantity |
|---|---|---|---|---|
| 1 | Galaxy S21 | Electronics | 45999.00 | 150 |
| 2 | Nike Shoes | Fashion | 3499.00 | 80 |

### orders
| order_id | customer_id | order_date | total_amount | status |
|---|---|---|---|---|
| 101 | 1 | 2024-01-15 | 45999.00 | Completed |
| 102 | 2 | 2024-01-16 | 5998.00 | Completed |

### order_items
| order_item_id | order_id | product_id | quantity | unit_price | subtotal |
|---|---|---|---|---|---|
| 501 | 101 | 1 | 1 | 45999.00 | 45999.00 |
| 502 | 102 | 2 | 2 | 2999.00 | 5998.00 |
