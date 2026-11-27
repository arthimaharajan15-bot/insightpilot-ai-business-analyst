SCHEMA_METADATA = """
Tables in PostgreSQL database:

1. regions(region_id, region_name, country)
   - region_id: integer primary key
   - region_name: text ('North', 'South', 'East', 'West')
   - country: text

2. customers(customer_id, customer_name, segment, region_id)
   - customer_id: integer primary key
   - customer_name: text
   - segment: text ('Consumer', 'Corporate', 'Home Office')
   - region_id: integer foreign key -> regions.region_id

3. products(product_id, product_name, category, sub_category, unit_price, margin_ratio)
   - product_id: integer primary key
   - product_name: text
   - category: text ('Office Supplies', 'Furniture', 'Technology')
   - sub_category: text
   - unit_price: numeric
   - margin_ratio: numeric

4. orders(order_id, customer_id, region_id, order_date, status)
   - order_id: integer primary key
   - customer_id: integer foreign key -> customers.customer_id
   - region_id: integer foreign key -> regions.region_id
   - order_date: timestamp / date
   - status: text ('Completed', 'Returned')

5. order_items(order_item_id, order_id, product_id, quantity, discount, sales, profit)
   - order_item_id: integer primary key
   - order_id: integer foreign key -> orders.order_id
   - product_id: integer foreign key -> products.product_id
   - quantity: integer
   - discount: numeric
   - sales: numeric
   - profit: numeric

Common Join Keys:
- order_items.order_id = orders.order_id
- order_items.product_id = products.product_id
- orders.customer_id = customers.customer_id
- orders.region_id = regions.region_id

Business Rules:
- Revenue / Sales is stored in order_items.sales.
- Profit is stored in order_items.profit.
- Profit margin (%) can be computed as SUM(order_items.profit) / NULLIF(SUM(order_items.sales), 0) * 100.
- Filter orders.status = 'Completed' when measuring completed sales unless the user asks about returns.
"""


def get_schema_context(question: str = "") -> str:
    """Return schema documentation and domain rules for SQL generation."""
    _ = question
    return SCHEMA_METADATA.strip()