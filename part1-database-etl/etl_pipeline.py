import pandas as pd
import psycopg2
from sqlalchemy import create_engine
import os

# Database Connection String
DB_CONN = "postgresql://neondb_owner:npg_h5Wex3KqAyBj@ep-polished-cloud-adl6qoji-pooler.c-2.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "../data")
REPORT_FILE = os.path.join(BASE_DIR, "data_quality_report.txt")

def extract_data():
    print("Extracting data...")
    customers = pd.read_csv(os.path.join(DATA_DIR, "customers_raw.csv"))
    products = pd.read_csv(os.path.join(DATA_DIR, "products_raw.csv"))
    sales = pd.read_csv(os.path.join(DATA_DIR, "sales_raw.csv"))
    return customers, products, sales

def transform_data(customers, products, sales):
    print("Transforming data...")
    report = []
    
    # Step 1: Clean Customer Data
    initial_customers = len(customers)
    # Deduplicate based on ID
    customers.drop_duplicates(subset=['customer_id'], keep='first', inplace=True)
    dedup_customers = initial_customers - len(customers)
    
    # Email is required, so drop rows if it's missing
    missing_emails = customers['email'].isnull().sum()
    customers.dropna(subset=['email'], inplace=True)
    
    # Format phone numbers: keep last 10 digits and add +91
    customers['phone'] = customers['phone'].astype(str).str.replace(r'\D', '', regex=True).str[-10:]
    customers['phone'] = '+91-' + customers['phone']

    # Fix date formats to ensure consistency
    customers['registration_date'] = pd.to_datetime(customers['registration_date'], dayfirst=False, errors='coerce')
    customers.dropna(subset=['registration_date'], inplace=True)
    
    # Step 2: Clean Product Data
    initial_products = len(products)
    products.drop_duplicates(subset=['product_id'], keep='first', inplace=True)
    
    # Price is critical for analysis, drop if missing
    missing_prices = products['price'].isnull().sum()
    products.dropna(subset=['price'], inplace=True)
    
    # Normalize categories (e.g., "electronics" -> "Electronics")
    products['category'] = products['category'].str.title()
    
    # Assume 0 stock if value is missing
    products['stock_quantity'] = products['stock_quantity'].fillna(0).astype(int)
    
    # Step 3: Clean Sales Data
    initial_sales = len(sales)
    sales.drop_duplicates(subset=['transaction_id'], keep='first', inplace=True)
    dedup_sales = initial_sales - len(sales)
    
    # Handle mixed date formats in transaction data
    sales['transaction_date'] = pd.to_datetime(sales['transaction_date'], dayfirst=False, errors='coerce')
    sales.dropna(subset=['transaction_date'], inplace=True)
    
    # Ensure referential integrity: drop sales with missing keys
    missing_sales_ids = sales['customer_id'].isnull().sum() + sales['product_id'].isnull().sum()
    sales.dropna(subset=['customer_id', 'product_id'], inplace=True)
    
    report.append("Data Quality Report")
    report.append("===================")
    report.append(f"Customers: Processed {initial_customers}, Duplicates Removed {dedup_customers}, Missing Emails Removed {missing_emails}")
    report.append(f"Products: Processed {initial_products}, Missing Prices Removed {missing_prices}")
    report.append(f"Sales: Processed {initial_sales}, Duplicates Removed {dedup_sales}, Missing IDs Removed {missing_sales_ids}")
    
    return customers, products, sales, "\n".join(report)

def load_data(customers, products, sales):
    print("Loading data...")
    engine = create_engine(DB_CONN.replace("postgresql://", "postgresql+psycopg2://"))
    
    # Create tables (using raw SQL for exact schema match)
    with psycopg2.connect(DB_CONN) as conn:
        with conn.cursor() as cur:
            # Drop tables if exist to reset
            cur.execute("DROP TABLE IF EXISTS order_items CASCADE;")
            cur.execute("DROP TABLE IF EXISTS orders CASCADE;")
            cur.execute("DROP TABLE IF EXISTS products CASCADE;")
            cur.execute("DROP TABLE IF EXISTS customers CASCADE;")
            
            # Create Customers
            cur.execute("""
                CREATE TABLE customers (
                    customer_id SERIAL PRIMARY KEY,
                    original_id VARCHAR(20), -- To map CSV ID
                    first_name VARCHAR(50) NOT NULL,
                    last_name VARCHAR(50) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    phone VARCHAR(20),
                    city VARCHAR(50),
                    registration_date DATE
                );
            """)
            
            # Create Products
            cur.execute("""
                CREATE TABLE products (
                    product_id SERIAL PRIMARY KEY,
                    original_id VARCHAR(20),
                    product_name VARCHAR(100) NOT NULL,
                    category VARCHAR(50) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    stock_quantity INT DEFAULT 0
                );
            """)
            
            # Create Orders
            cur.execute("""
                CREATE TABLE orders (
                    order_id SERIAL PRIMARY KEY,
                    customer_id INT NOT NULL,
                    order_date DATE NOT NULL,
                    total_amount DECIMAL(10,2) NOT NULL,
                    status VARCHAR(20) DEFAULT 'Pending',
                    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
                );
            """)
            
            # Create Order Items
            cur.execute("""
                CREATE TABLE order_items (
                    order_item_id SERIAL PRIMARY KEY,
                    order_id INT NOT NULL,
                    product_id INT NOT NULL,
                    quantity INT NOT NULL,
                    unit_price DECIMAL(10,2) NOT NULL,
                    subtotal DECIMAL(10,2) NOT NULL,
                    FOREIGN KEY (order_id) REFERENCES orders(order_id),
                    FOREIGN KEY (product_id) REFERENCES products(product_id)
                );
            """)
            conn.commit()

    # 1. Load Customers
    # We need to map the CSV IDs (C001) to the new DB IDs (1, 2, 3...)
    customers['original_id'] = customers['customer_id']
    
    cust_df = customers[['original_id', 'first_name', 'last_name', 'email', 'phone', 'city', 'registration_date']].copy()
    cust_df.to_sql('customers', engine, if_exists='append', index=False)
    
    # Get the mapping back from the database
    cust_map = pd.read_sql("SELECT original_id, customer_id FROM customers", engine)
    cust_map_dict = dict(zip(cust_map['original_id'], cust_map['customer_id']))
    
    # 2. Load Products
    products['original_id'] = products['product_id']
    prod_df = products[['original_id', 'product_name', 'category', 'price', 'stock_quantity']].copy()
    prod_df.to_sql('products', engine, if_exists='append', index=False)
    
    # Get product ID mapping
    prod_map = pd.read_sql("SELECT original_id, product_id FROM products", engine)
    prod_map_dict = dict(zip(prod_map['original_id'], prod_map['product_id']))
    
    # 3. Load Orders and Items
    # Replace CSV IDs with actual Database Foreign Keys
    sales['db_customer_id'] = sales['customer_id'].map(cust_map_dict)
    sales['db_product_id'] = sales['product_id'].map(prod_map_dict)
    
    # Drop any records where we couldn't find the parent customer/product
    sales.dropna(subset=['db_customer_id', 'db_product_id'], inplace=True)
    
    # Prepare Order headers (unique transaction_id)
    orders_group = sales.groupby('transaction_id').agg({
        'db_customer_id': 'first',
        'transaction_date': 'first',
        'status': 'first'
    }).reset_index()
    
    # Insert Orders one by one to get their new IDs, then insert their items
    # This ensures referential integrity between Orders and OrderItems
    
    loaded_orders = 0
    
    with psycopg2.connect(DB_CONN) as conn:
        with conn.cursor() as cur:
            for _, row in orders_group.iterrows():
                # Calculate total amount for this order
                order_items = sales[sales['transaction_id'] == row['transaction_id']]
                total_amt = (order_items['quantity'] * order_items['unit_price']).sum()
                
                cur.execute("""
                    INSERT INTO orders (customer_id, order_date, total_amount, status)
                    VALUES (%s, %s, %s, %s)
                    RETURNING order_id;
                """, (int(row['db_customer_id']), row['transaction_date'], float(total_amt), row['status']))
                
                new_order_id = cur.fetchone()[0]
                loaded_orders += 1
                
                # Insert Items
                for _, item in order_items.iterrows():
                    subtotal = item['quantity'] * item['unit_price']
                    cur.execute("""
                        INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
                        VALUES (%s, %s, %s, %s, %s);
                    """, (new_order_id, int(item['db_product_id']), int(item['quantity']), float(item['unit_price']), float(subtotal)))
            
            conn.commit()
            
    return f"Loaded {loaded_orders} orders successfully."

def main():
    customers, products, sales = extract_data()
    customers, products, sales, report_text = transform_data(customers, products, sales)
    
    load_result = load_data(customers, products, sales)
    
    full_report = report_text + "\n" + load_result
    
    with open(REPORT_FILE, "w") as f:
        f.write(full_report)
    
    print("ETL Pipeline Completed.")
    print(full_report)

if __name__ == "__main__":
    main()
