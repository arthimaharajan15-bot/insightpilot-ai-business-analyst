from pathlib import Path
import numpy as np
import pandas as pd


def generate_ecommerce_data(output_dir: Path, seed: int = 42) -> None:
    """Generate relational e-commerce CSV files for InsightPilot."""
    rng = np.random.default_rng(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    regions_df = pd.DataFrame(
        [
            {"region_id": 1, "region_name": "North", "country": "United States"},
            {"region_id": 2, "region_name": "South", "country": "United States"},
            {"region_id": 3, "region_name": "East", "country": "United States"},
            {"region_id": 4, "region_name": "West", "country": "United States"},
        ]
    )

    segments = ["Consumer", "Corporate", "Home Office"]
    customers_df = pd.DataFrame(
        {
            "customer_id": range(1, 201),
            "customer_name": [f"Customer_{i:03d}" for i in range(1, 201)],
            "segment": rng.choice(segments, size=200, p=[0.52, 0.30, 0.18]),
            "region_id": rng.integers(1, 5, size=200),
        }
    )

    catalog = [
        ("Office Supplies", "Paper", 28.0, 0.35),
        ("Office Supplies", "Binders", 42.0, 0.30),
        ("Office Supplies", "Storage", 75.0, 0.25),
        ("Furniture", "Chairs", 260.0, 0.22),
        ("Furniture", "Tables", 480.0, 0.16),
        ("Furniture", "Bookcases", 340.0, 0.18),
        ("Technology", "Phones", 520.0, 0.28),
        ("Technology", "Accessories", 85.0, 0.38),
        ("Technology", "Monitors", 310.0, 0.26),
    ]
    products_df = pd.DataFrame(
        [
            {
                "product_id": idx + 1,
                "product_name": f"{sub_cat} Model {idx + 1}",
                "category": cat,
                "sub_category": sub_cat,
                "unit_price": base_price,
                "margin_ratio": margin,
            }
            for idx, (cat, sub_cat, base_price, margin) in enumerate(catalog)
        ]
    )

    dates = pd.date_range("2025-01-01", "2026-10-31", freq="D")
    order_dates = rng.choice(dates, size=1200, replace=True)
    orders_df = pd.DataFrame(
        {
            "order_id": range(1001, 2201),
            "customer_id": rng.integers(1, 201, size=1200),
            "region_id": rng.integers(1, 5, size=1200),
            "order_date": pd.to_datetime(order_dates).strftime("%Y-%m-%d"),
            "status": rng.choice(["Completed", "Returned"], size=1200, p=[0.94, 0.06]),
        }
    )

    items_rows = []
    item_id = 1
    for _, order in orders_df.iterrows():
        num_items = int(rng.integers(1, 5))
        chosen_prods = rng.choice(products_df["product_id"].to_numpy(), size=num_items, replace=False)
        for pid in chosen_prods:
            prod = products_df.loc[products_df["product_id"] == pid].iloc[0]
            qty = int(rng.integers(1, 8))
            discount = float(rng.choice([0.0, 0.05, 0.10, 0.15, 0.20], p=[0.50, 0.20, 0.15, 0.10, 0.05]))
            gross_sales = round(float(prod["unit_price"]) * qty * (1.0 - discount), 2)
            profit = round(gross_sales * (float(prod["margin_ratio"]) - discount * 0.5), 2)
            items_rows.append(
                {
                    "order_item_id": item_id,
                    "order_id": int(order["order_id"]),
                    "product_id": int(pid),
                    "quantity": qty,
                    "discount": discount,
                    "sales": gross_sales,
                    "profit": profit,
                }
            )
            item_id += 1

    order_items_df = pd.DataFrame(items_rows)

    regions_df.to_csv(output_dir / "regions.csv", index=False)
    customers_df.to_csv(output_dir / "customers.csv", index=False)
    products_df.to_csv(output_dir / "products.csv", index=False)
    orders_df.to_csv(output_dir / "orders.csv", index=False)
    order_items_df.to_csv(output_dir / "order_items.csv", index=False)
    print(f"Generated {len(orders_df)} orders and {len(order_items_df)} order items in {output_dir}")


if __name__ == "__main__":
    generate_ecommerce_data(Path("data"))