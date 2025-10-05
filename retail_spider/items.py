# retail_spider/items.py
import scrapy

class ProductItem(scrapy.Item):
    asin = scrapy.Field()
    url = scrapy.Field()
    title = scrapy.Field()
    brand = scrapy.Field()
    category = scrapy.Field()
    price_raw = scrapy.Field()
    rating_raw = scrapy.Field()
    reviews_raw = scrapy.Field()
    best_seller_rank = scrapy.Field()
    stock_status = scrapy.Field()
    scraped_at = scrapy.Field()
    raw_html = scrapy.Field()       # keep the full page for audit / future re‑parse
