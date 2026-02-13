# ⚡ Quick Start Guide - Visual Web Scraper

**Get up and running in 5 minutes**

---

## 1️⃣ Installation (2 minutes)

```bash
# Clone the repository
git clone https://github.com/morganmadelaine/visual-web-scraper.git
cd visual-web-scraper

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 2️⃣ First Scrape (2 minutes)

### Edit Configuration

Open `config/config.yaml` and enable a test target:

```yaml
targets:
  test_example:
    name: "Example Website"
    url: "https://example.com"
    enabled: true
    selectors:
      title: "h1"
      content: "p"
```

### Run Scraper

```bash
python -m src.scraper --targets test_example
```

### Check Results

```bash
# View screenshots
ls data/raw/

# View extracted data
cat data/processed/scraped_data_*.csv
```

---

## 3️⃣ Customize for Your Target (1 minute)

### Real Estate Example

```yaml
targets:
  my_real_estate:
    name: "My Real Estate Site"
    url: "https://your-site.com/properties"
    enabled: true
    selectors:
      price: ".listing-price"
      location: ".listing-location"
      rooms: ".listing-rooms"
```

### Stock Market Example

```yaml
targets:
  my_stocks:
    name: "Stock Prices"
    url: "https://finance.yahoo.com/quote/AAPL"
    enabled: true
    selectors:
      price: "[data-symbol='AAPL']"
      change: ".priceChange"
```

### Run Your Custom Scraper

```bash
python -m src.scraper --targets my_real_estate
# or
python -m src.scraper --targets my_stocks
```

---

## 🎯 Next Steps

1. **Read the full README**: [README.md](README.md)
2. **Detailed implementation**: [docs/IMPLEMENTATION_GUIDE.md](docs/IMPLEMENTATION_GUIDE.md)
3. **Git workflow**: [docs/GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md)

---

## 🆘 Troubleshooting

### "ChromeDriver not found"
Already handled by `webdriver-manager` in requirements.txt. Just run `pip install -r requirements.txt` again.

### "Tesseract not found"
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

### Browser doesn't open
Set `headless: false` in `config/config.yaml` to see the browser window.

---

**Happy Scraping! 🤖**
