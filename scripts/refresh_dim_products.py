#!/usr/bin/env python
import pandas as pd, sqlalchemy as sa, datetime as dt, os, re

# -----------------------------------------------------------------
# Config – read from environment (so the same values work in Docker)
# -----------------------------------------------------------------
pg_cfg = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", 5433)),
    "dbname": os.getenv("POSTGRES_DB", "retail"),
    "user": os.getenv("POSTGRES_USER", "postgres"),
    "password": os.getenv("POSTGRES_PASSWORD", "password"),
}

engine = sa.create_engine(
    f"postgresql://{pg_cfg['user']}:{pg_cfg['password']}@{pg_cfg['host']}:{pg_cfg['port']}/{pg_cfg['dbname']}"
)

# -----------------------------------------------------------------
# Load raw data
# -----------------------------------------------------------------
raw_df = pd.read_sql(
    """
    SELECT asin, title, brand, category,
           price_raw, rating_raw, reviews_raw,
           best_seller_rank, stock_status, scraped_at
    FROM raw_amazon_products
    """,
    engine,
)

# -----------------------------------------------------------------
# Cleaning helpers
# -----------------------------------------------------------------
def clean_price(txt):
    if not txt:
        return None
    return float(txt.replace("₹", "").replace(",", "").strip())

def clean_rating(txt):
    if not txt:
        return None
    m = re.search(r"([\d\.]+)", txt)
    return float(m.group(1)) if m else None

def clean_reviews(txt):
    if not txt:
        return None
    m = re.search(r"(\d+)", txt.replace(",", ""))
    return int(m.group(1)) if m else None

# -----------------------------------------------------------------
# Apply cleaning
# -----------------------------------------------------------------
raw_df["price"] = raw_df["price_raw"].apply(clean_price)
raw_df["rating"] = raw_df["rating_raw"].apply(clean_rating)
raw_df["reviews_cnt"] = raw_df["reviews_raw"].apply(clean_reviews)

# -----------------------------------------------------------------
# Upsert into dim_product (create table if needed)
# -----------------------------------------------------------------
upsert_sql = """
INSERT INTO dim_product (
    asin, title, brand, category,
    price, rating, reviews_cnt,
    best_seller_rank, stock_status, last_seen
) VALUES (
    %(asin)s, %(title)s, %(brand)s, %(category)s,
    %(price)s, %(rating)s, %(reviews_cnt)s,
    %(best_seller_rank)s, %(stock_status)s, %(last_seen)s
)
ON CONFLICT (asin) DO UPDATE SET
    title = EXCLUDED.title,
    brand = EXCLUDED.brand,
    category = EXCLUDED.category,
    price = EXCLUDED.price,
    rating = EXCLUDED.rating,
    reviews_cnt = EXCLUDED.reviews_cnt,
    best_seller_rank = EXCLUDED.best_seller_rank,
    stock_status = EXCLUDED.stock_status,
    last_seen = EXCLUDED.last_seen;
"""

with engine.begin() as conn:
    for _, row in raw_df.iterrows():
        conn.execute(
            sa.text(upsert_sql),
            {
                "asin": row["asin"],
                "title": row["title"],
                "brand": row["brand"],
                "category": row["category"],
                "price": row["price"],
                "rating": row["rating"],
                "reviews_cnt": row["reviews_cnt"],
                "best_seller_rank": row["best_seller_rank"],
                "stock_status": row["stock_status"],
                "last_seen": dt.datetime.utcnow(),
            },
        )
print("✅ dim_product refreshed")
