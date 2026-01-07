# Star Schema Design Documentation

## Section 1: Schema Overview

### FACT TABLE: fact_sales
**Grain:** One row per product per order line item (Transaction Line Item).
**Business Process:** Sales transactions.

**Measures (Numeric Facts):**
- `quantity_sold`: Number of units sold.
- `unit_price`: Price per unit at time of sale.
- `discount_amount`: Discount applied (if any).
- `total_amount`: Final amount (quantity × unit_price - discount).

**Foreign Keys:**
- `date_key` → `dim_date`
- `product_key` → `dim_product`
- `customer_key` → `dim_customer`

### DIMENSION TABLE: dim_date
**Purpose:** Date dimension for time-based analysis.
**Type:** Conformed dimension.
**Attributes:**
- `date_key` (PK): Surrogate key (integer, format: YYYYMMDD).
- `full_date`: Actual date.
- `day_of_week`: Monday, Tuesday, etc.
- `day_of_month`: 1-31.
- `month`: 1-12.
- `month_name`: January, February, etc.
- `quarter`: Q1, Q2, Q3, Q4.
- `year`: 2023, 2024, etc.
- `is_weekend`: Boolean (True/False).

### DIMENSION TABLE: dim_product
**Purpose:** Stores product attributes for slicing and dicing.
**Attributes:**
- `product_key` (PK): Surrogate key (Auto Increment).
- `product_id`: Natural key from source system.
- `product_name`: Name of the product.
- `category`: Product category.
- `subcategory`: Product subcategory.
- `unit_price`: Current list price.

### DIMENSION TABLE: dim_customer
**Purpose:** Stores customer demographics.
**Attributes:**
- `customer_key` (PK): Surrogate key (Auto Increment).
- `customer_id`: Natural key from source system.
- `customer_name`: Full name.
- `city`: City.
- `state`: State.
- `customer_segment`: Segment (e.g., Retail, Corporate).

## Section 2: Design Decisions

1.  **Granularity (Transaction Line-Item Level)**:
    We chose the lowest level of granularity (one row per line item) to ensure maximum flexibility. This allows us to answer questions at any level of aggregation—from individual product sales to daily, monthly, or yearly summaries. Aggregated tables (e.g., monthly sales) can be derived from this, but you cannot drill down if you start with aggregated data.

2.  **Surrogate Keys**:
    We use integer surrogate keys (e.g., `customer_key`) instead of natural keys (e.g., `customer_id` like 'C001').
    -   **Performance**: Integers join faster than strings.
    -   **History**: If 'C001' is reused or changed in the source system, the warehouse remains stable.
    -   **Independence**: The warehouse is decoupled from source system constraints.

3.  **Drill-Down and Roll-Up**:
    The dimensional design supports hierarchical analysis.
    -   **Roll-Up**: `dim_date` allows rolling up from Day → Month → Quarter → Year. `dim_product` allows Product → Subcategory → Category.
    -   **Drill-Down**: Users can start at "Yearly Sales" and drill down to "Monthly" or "Daily" sales using the attributes in `dim_date`.

## Section 3: Sample Data Flow

**Source Transaction:**
Order #101, Customer "John Doe" (C001), Product "Laptop" (P005), Qty: 2, Price: 50000, Date: 2024-01-15

**Becomes in Data Warehouse:**

**fact_sales:**
```json
{
  "sale_key": 1001,
  "date_key": 20240115,
  "product_key": 5,
  "customer_key": 12,
  "quantity_sold": 2,
  "unit_price": 50000.00,
  "total_amount": 100000.00
}
```

**dim_date:**
```json
{
  "date_key": 20240115,
  "full_date": "2024-01-15",
  "month": 1,
  "quarter": "Q1",
  "year": 2024,
  "is_weekend": false
}
```

**dim_product:**
```json
{
  "product_key": 5,
  "product_id": "P005",
  "product_name": "Laptop",
  "category": "Electronics"
}
```

**dim_customer:**
```json
{
  "customer_key": 12,
  "customer_id": "C001",
  "customer_name": "John Doe",
  "city": "Mumbai"
}
```
