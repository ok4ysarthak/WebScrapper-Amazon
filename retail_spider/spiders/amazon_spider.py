import scrapy
import datetime
from bs4 import BeautifulSoup
from retail_spider.items import ProductItem


class AmazonSpider(scrapy.Spider):
    name = "amazon"
    allowed_domains = ["amazon.com", "amazon.in"]   # <-- allow both sites

    # -------------------------------------------------
    # Put **clean** URLs here (no query string is needed)
    # -------------------------------------------------
    start_urls = [
        # Example from the link you posted:
        "https://www.amazon.in/dp/B0F9TT7Z5Q",
        # Add any other product URLs you want to crawl:
        # "https://www.amazon.com/dp/B09G3HRMVS",
    ]

    # -----------------------------------------------------------------
    # If you ever need JavaScript rendering (rare for price/rating)
    # uncomment the method below and set meta["playwright"]=True
    # -----------------------------------------------------------------
    # def start_requests(self):
    #     for url in self.start_urls:
    #         yield scrapy.Request(url, meta={"playwright": True}, dont_filter=True)

    # -----------------------------------------------------------------
    # Main parsing routine – unchanged except for the robust ASIN extraction
    # -----------------------------------------------------------------
    def parse(self, response):
        raw_html = response.body
        soup = BeautifulSoup(response.text, "lxml")

        # ---- ASIN (robust against query strings) ----
        asin_part = response.url.split("/dp/")[-1]
        asin = asin_part.split("?")[0].split("#")[0]

        # ---- Title -------------------------------------------------
        title_tag = soup.select_one("#productTitle")
        title = title_tag.get_text(strip=True) if title_tag else None

        # ---- Brand -------------------------------------------------
        brand_tag = soup.select_one("#bylineInfo")
        brand = brand_tag.get_text(strip=True) if brand_tag else None

        # ---- Breadcrumb Category ------------------------------------
        crumbs = [
            c.get_text(strip=True)
            for c in soup.select("#wayfinding-breadcrumbs_container li")
        ]
        category = " > ".join(crumbs) if crumbs else None

        # ---- Price -------------------------------------------------
        price_tag = soup.select_one(
            "#priceblock_ourprice, #priceblock_dealprice, #price_inside_buybox"
        )
        price_raw = price_tag.get_text(strip=True) if price_tag else None

        # ---- Rating ------------------------------------------------
        rating_tag = soup.select_one("i.a-icon-star span")
        rating_raw = rating_tag.get_text(strip=True) if rating_tag else None

        # ---- Reviews count -----------------------------------------
        reviews_tag = soup.select_one("#acrCustomerReviewText")
        reviews_raw = reviews_tag.get_text(strip=True) if reviews_tag else None

        # ---- Best‑seller rank (if present) -------------------------
        rank_tag = soup.select_one(
            "#productDetails_detailBullets_sections1 .a-section span"
        )
        best_seller_rank = rank_tag.get_text(strip=True) if rank_tag else None

        # ---- Stock status -----------------------------------------
        stock_tag = soup.select_one("#availability span")
        stock_status = stock_tag.get_text(strip=True) if stock_tag else None

        # ---------------------------------------------------------
        yield ProductItem(
            asin=asin,
            url=response.url,
            title=title,
            brand=brand,
            category=category,
            price_raw=price_raw,
            rating_raw=rating_raw,
            reviews_raw=reviews_raw,
            best_seller_rank=best_seller_rank,
            stock_status=stock_status,
            scraped_at=datetime.datetime.utcnow(),
            raw_html=raw_html,
        )
