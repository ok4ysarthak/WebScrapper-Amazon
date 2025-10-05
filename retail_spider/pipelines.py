import datetime
import psycopg2
import psycopg2.extras

class PostgresPipeline:
    def __init__(self, pg_cfg):
        self.pg_cfg = pg_cfg
        self.conn = None

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getdict('POSTGRES_CONN'))

    # --------------------------------------------------------------
    def open_spider(self, spider):
        self.conn = psycopg2.connect(**self.pg_cfg)
        self.conn.autocommit = True
        self._ensure_table()

    def close_spider(self, spider):
        if self.conn:
            self.conn.close()

    # --------------------------------------------------------------
    def _ensure_table(self):
        sql = '''
            CREATE TABLE IF NOT EXISTS raw_amazon_products (
                asin TEXT PRIMARY KEY,
                url TEXT,
                title TEXT,
                brand TEXT,
                category TEXT,
                price_raw TEXT,
                rating_raw TEXT,
                reviews_raw TEXT,
                best_seller_rank TEXT,
                stock_status TEXT,
                scraped_at TIMESTAMP,
                raw_html BYTEA
            );
        '''
        with self.conn.cursor() as cur:
            cur.execute(sql)

    # --------------------------------------------------------------
    def process_item(self, item, spider):
        upsert = '''
            INSERT INTO raw_amazon_products (
                asin, url, title, brand, category,
                price_raw, rating_raw, reviews_raw,
                best_seller_rank, stock_status,
                scraped_at, raw_html
            ) VALUES (
                %(asin)s, %(url)s, %(title)s, %(brand)s, %(category)s,
                %(price_raw)s, %(rating_raw)s, %(reviews_raw)s,
                %(best_seller_rank)s, %(stock_status)s,
                %(scraped_at)s, %(raw_html)s
            )
            ON CONFLICT (asin) DO UPDATE SET
                url = EXCLUDED.url,
                title = EXCLUDED.title,
                brand = EXCLUDED.brand,
                category = EXCLUDED.category,
                price_raw = EXCLUDED.price_raw,
                rating_raw = EXCLUDED.rating_raw,
                reviews_raw = EXCLUDED.reviews_raw,
                best_seller_rank = EXCLUDED.best_seller_rank,
                stock_status = EXCLUDED.stock_status,
                scraped_at = EXCLUDED.scraped_at,
                raw_html = EXCLUDED.raw_html;
        '''
        payload = {
            'asin'            : item['asin'],
            'url'             : item['url'],
            'title'           : item['title'],
            'brand'           : item['brand'],
            'category'        : item['category'],
            'price_raw'       : item['price_raw'],
            'rating_raw'      : item['rating_raw'],
            'reviews_raw'     : item['reviews_raw'],
            'best_seller_rank': item['best_seller_rank'],
            'stock_status'    : item['stock_status'],
            'scraped_at'      : datetime.datetime.utcnow(),
            'raw_html'        : psycopg2.Binary(item['raw_html']),
        }
        with self.conn.cursor() as cur:
            cur.execute(upsert, payload)
        return item
