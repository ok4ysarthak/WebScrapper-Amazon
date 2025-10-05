# --------------------------------------------------------------
#  Base image – Python 3.11 on Debian Bullseye (still slim)
# --------------------------------------------------------------
FROM python:3.11-slim-bullseye

# --------------------------------------------------------------
#  System packages needed for psycopg2 and (optional) Playwright
# --------------------------------------------------------------
RUN apt-get update && apt-get install -y --no-install-recommends \
        gcc \
        libpq-dev \
        curl \
        gnupg \
        # ---- Playwright required libs (fonts, X11, etc.) ----
        fonts-noto-color-emoji \
        fonts-dejavu-core \
        libnss3 \
        libatk-bridge2.0-0 \
        libx11-xcb1 \
        libxcomposite1 \
        libxrandr2 \
        libasound2 \
        libgbm1 \
        libpangocairo-1.0-0 \
        libpango-1.0-0 \
        libatk1.0-0 \
        libcairo2 \
        libcups2 \
        libdbus-1-3 \
        libexpat1 \
        libglib2.0-0 \
        libgtk-3-0 \
        libnspr4 \
        libxdamage1 \
        libxfixes3 \
        libxss1 \
        libxtst6 \
    && rm -rf /var/lib/apt/lists/*

# --------------------------------------------------------------
#  Install Python requirements
# --------------------------------------------------------------
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --------------------------------------------------------------
#  Install Playwright browsers (you can comment this line if you never need Playwright)
# --------------------------------------------------------------
RUN python -m playwright install chromium

# --------------------------------------------------------------
#  Copy the source code
# --------------------------------------------------------------
WORKDIR /app
COPY . .

# --------------------------------------------------------------
#  Run as a non‑root user (safer)
# --------------------------------------------------------------
ARG UID=1000
ARG GID=1000
RUN groupadd -g ${GID} scraper && \
    useradd -m -u ${UID} -g ${GID} scraper
USER scraper

# --------------------------------------------------------------
#  Entrypoint + default command
# --------------------------------------------------------------
ENTRYPOINT ["/app/docker/entrypoint.sh"]
CMD ["scrapy", "crawl", "amazon"]
