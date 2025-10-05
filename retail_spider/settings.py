import os

BOT_NAME = 'retail_spider'

SPIDER_MODULES = ['retail_spider.spiders']
NEWSPIDER_MODULE = 'retail_spider.spiders'

# --------------------------------------------------------------
# Polite defaults
# --------------------------------------------------------------
ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 1.5
RANDOMIZE_DOWNLOAD_DELAY = True
CONCURRENT_REQUESTS_PER_DOMAIN = 2
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 2
AUTOTHROTTLE_MAX_DELAY = 5
RETRY_ENABLED = True
RETRY_TIMES = 4
RETRY_HTTP_CODES = [429, 500, 502, 503, 504, 522, 524]

# --------------------------------------------------------------
# User‑Agent pool
# --------------------------------------------------------------
USER_AGENT_POOL = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15",
]

# --------------------------------------------------------------
# Downloader middlewares
# --------------------------------------------------------------
DOWNLOADER_MIDDLEWARES = {
    'retail_spider.middlewares.RotateUserAgentMiddleware': 400,
    'retail_spider.middlewares.BlockedResponseMiddleware': 500,
    'scrapy.downloadermiddlewares.retry.RetryMiddleware': 550,
    'scrapy.downloadermiddlewares.redirect.RedirectMiddleware': 600,
}

# --------------------------------------------------------------
# Pipelines
# --------------------------------------------------------------
ITEM_PIPELINES = {
    'retail_spider.pipelines.PostgresPipeline': 300,
}

# --------------------------------------------------------------
# PostgreSQL connection – values are taken from the container env‑vars
# --------------------------------------------------------------
POSTGRES_CONN = {
    'host'    : os.getenv('POSTGRES_HOST', 'localhost'),
    'port'    : int(os.getenv('POSTGRES_PORT', '5432')),
    'dbname'  : os.getenv('POSTGRES_DB', 'retail'),
    'user'    : os.getenv('POSTGRES_USER', 'postgres'),
    'password': os.getenv('POSTGRES_PASSWORD', 'password'),
}

LOG_LEVEL = 'INFO'
