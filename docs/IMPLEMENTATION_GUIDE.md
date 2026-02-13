# 📘 Implementation Guide - Visual Web Scraper

**Complete guide to understanding, customizing, and deploying the Visual Web Scraper**

---

## Table of Contents
1. [Understanding the Architecture](#1-understanding-the-architecture)
2. [Component Deep Dive](#2-component-deep-dive)
3. [Step-by-Step Setup](#3-step-by-step-setup)
4. [Customizing for Your Use Case](#4-customizing-for-your-use-case)
5. [Production Deployment](#5-production-deployment)
6. [Troubleshooting](#6-troubleshooting)
7. [Performance Optimization](#7-performance-optimization)

---

## 1. Understanding the Architecture

### System Overview

The Visual Web Scraper is built on **4 core modules**:

```
┌─────────────────────────────────────────────┐
│        VisualScraper (Orchestrator)        │
│  Coordinates all operations & data flow     │
└────────┬────────────┬────────────┬──────────┘
         │            │            │
    ┌────▼───┐   ┌───▼────┐   ┌──▼─────────┐
    │Automation│ │ Vision │   │   Data     │
    │Controller│ │ Engine │   │ Processor  │
    └──────────┘ └────────┘   └────────────┘
```

### Data Flow

```
1. CONFIG LOADING
   └─> Load YAML → Initialize components

2. NAVIGATION
   └─> Setup browser → Navigate to URL → Wait for load

3. SCREENSHOT CAPTURE
   ├─> Full page screenshot (for reference)
   └─> Specific region screenshot (for OCR)

4. DATA EXTRACTION
   ├─> Try CSS selectors first (fastest)
   └─> Fallback to OCR if selectors fail

5. DATA PROCESSING
   ├─> Parse prices, numbers, dates
   ├─> Clean and validate data
   └─> Structure into DataFrame

6. EXPORT
   └─> Save to CSV/JSON/Parquet
```

---

## 2. Component Deep Dive

### 2.1 VisionEngine (`vision.py`)

**Purpose:** Handle all computer vision and OCR operations

**Key Methods:**

```python
# OCR Text Extraction
extract_text(image, lang="eng")
# Returns: {"text": str, "confidence": float}

# Template Matching
find_template(screenshot, template, threshold=0.7)
# Returns: (x, y, width, height) or None

# Pixel Color Detection
detect_pixel_color(image, x, y, target_color, tolerance=10)
# Returns: bool

# Image Preprocessing
preprocess_image(image, grayscale=True, threshold=True, denoise=True)
# Returns: numpy array
```

**How it works:**

1. **Image Preprocessing** - Enhance image quality
   ```python
   # Grayscale conversion
   gray_img = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
   
   # Denoising
   denoised = cv2.fastNlMeansDenoising(gray_img)
   
   # Binary threshold
   _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
   ```

2. **OCR Execution**
   ```python
   # Tesseract
   data = pytesseract.image_to_data(processed_img, output_type=pytesseract.Output.DICT)
   
   # EasyOCR
   results = easyocr_reader.readtext(img)
   ```

3. **Confidence Filtering** - Only keep text above threshold
   ```python
   for i, conf in enumerate(data['conf']):
       if conf > self.confidence_threshold:
           text_parts.append(data['text'][i])
   ```

**When to use each OCR engine:**

- **Tesseract**: Faster, better for Latin scripts, good for simple layouts
- **EasyOCR**: Slower but more accurate, handles rotated text, supports more languages

---

### 2.2 AutomationController (`automation.py`)

**Purpose:** Browser automation and interaction

**Key Methods:**

```python
# Browser Setup
setup_browser() → webdriver.Chrome

# Navigation
navigate_to(url) → bool

# Screenshot Capture
take_screenshot(filename=None, region=None) → PIL.Image

# Element Interaction
find_element(by, value, timeout=10) → WebElement
click_element(by, value, retry=3) → bool
get_element_text(by, value) → str

# Mouse/Keyboard Control
mouse_move(x, y, duration=0.5)
mouse_click(x, y)
type_text(text, interval=0.1)
press_key(key)
```

**Browser Configuration Best Practices:**

```yaml
browser:
  # Development
  headless: false  # See browser for debugging
  window_size: [1920, 1080]
  
  # Production
  headless: true   # No GUI needed
  user_agent: "Mozilla/5.0..."  # Avoid detection
```

**Anti-Detection Techniques:**

```python
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)
```

---

### 2.3 DataProcessor (`data_processor.py`)

**Purpose:** Parse, clean, and export scraped data

**Key Methods:**

```python
# Parsing
parse_price(text, currency="EUR") → dict
parse_number(text) → float
parse_percentage(text) → float
parse_date(text, formats=None) → datetime

# Cleaning
clean_text(text) → str

# Export
export_to_csv(df, filepath) → bool
export_to_json(df, filepath) → bool
export_data(df, filepath) → bool  # Uses config format
```

**Price Parsing Examples:**

```python
# European format
parse_price("1 234 567,89 €")
# → {'value': 1234567.89, 'currency': 'EUR'}

# US format
parse_price("$1,234,567.89")
# → {'value': 1234567.89, 'currency': 'USD'}

# Numbers only
parse_price("1234567,89")
# → {'value': 1234567.89, 'currency': 'EUR' (default)}
```

**Number Parsing with Custom Separators:**

```yaml
data:
  number_parsing:
    decimal_separator: ","     # France: 1234,56
    thousands_separator: " "   # France: 1 234 567
```

---

### 2.4 VisualScraper (`scraper.py`)

**Purpose:** Main orchestrator - coordinates all components

**Main Workflow:**

```python
def run(targets=None, save_screenshots=True, save_results=True):
    1. Setup browser (once for all targets)
    2. For each target:
       a. Navigate to URL
       b. Take screenshots
       c. Extract data (selectors + OCR)
       d. Process & validate
    3. Create DataFrame from all results
    4. Export to file
    5. Cleanup browser
```

**Error Handling Strategy:**

```python
try:
    result = scrape_target(target_name)
    if result:
        results.append(result)
    else:
        logger.warning(f"Failed to scrape {target_name}")
except Exception as e:
    logger.error(f"Error: {e}")
    continue  # Don't stop all scraping if one fails
```

---

## 3. Step-by-Step Setup

### Step 1: Install System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install -y \
    python3.11 \
    python3.11-venv \
    tesseract-ocr \
    tesseract-ocr-eng \
    tesseract-ocr-fra \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev
```

**macOS:**
```bash
brew install python@3.11
brew install tesseract
brew install tesseract-lang
```

**Windows:**
1. Install Python 3.11 from [python.org](https://www.python.org/)
2. Install Tesseract from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
3. Add Tesseract to PATH

### Step 2: Project Setup

```bash
# Clone repo
git clone https://github.com/morganmadelaine/visual-web-scraper.git
cd visual-web-scraper

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python packages
pip install -r requirements.txt

# Verify installation
python -c "import selenium; import cv2; import pytesseract; print('✓ All imports successful')"
```

### Step 3: Configure First Target

Edit `config/config.yaml`:

```yaml
targets:
  test_example:
    name: "Test Example"
    url: "https://example.com"
    enabled: true
    selectors:
      title: "h1"
      content: ".content"
    screenshot_area:
      x: 100
      y: 100
      width: 800
      height: 600
```

### Step 4: Test Run

```bash
# Run scraper
python -m src.scraper --targets test_example

# Check outputs
ls data/raw/         # Screenshots
ls data/processed/   # Extracted data
cat logs/scraper.log # Logs
```

---

## 4. Customizing for Your Use Case

### Use Case 1: Scraping E-commerce Prices

**Target Configuration:**

```yaml
targets:
  amazon_prices:
    name: "Amazon Product Prices"
    url: "https://www.amazon.com/s?k=laptop"
    enabled: true
    selectors:
      price: ".a-price-whole"
      rating: ".a-star-4"
      title: "h2.a-size-mini"
```

**Custom Processing:**

```python
# In scraper.py → _process_extracted_data()
elif target_name == "amazon_prices":
    if "price" in raw_data:
        # Parse Amazon price format
        price_text = raw_data["price"].replace(",", "")
        processed["price"] = float(price_text)
    
    if "rating" in raw_data:
        # Extract rating (e.g., "4.5 out of 5")
        match = re.search(r'(\d+\.\d+)', raw_data["rating"])
        if match:
            processed["rating"] = float(match.group(1))
```

### Use Case 2: Financial Dashboard Monitoring

**Target Configuration:**

```yaml
targets:
  stock_dashboard:
    name: "Stock Price Dashboard"
    url: "https://finance.internal-company.com/dashboard"
    enabled: true
    screenshot_area:
      x: 200
      y: 300
      width: 1200
      height: 800
```

**OCR-Based Extraction:**

```python
# The scraper will automatically:
# 1. Take screenshot of dashboard area
# 2. Run OCR on the region
# 3. Extract text

# Custom post-processing for stock data
def extract_stock_data(ocr_text):
    lines = ocr_text.split('\n')
    stocks = []
    
    for line in lines:
        # Pattern: "AAPL 150.25 +2.3%"
        match = re.search(r'([A-Z]{2,5})\s+([\d.]+)\s+([+-][\d.]+%)', line)
        if match:
            stocks.append({
                'ticker': match.group(1),
                'price': float(match.group(2)),
                'change': float(match.group(3).rstrip('%'))
            })
    
    return stocks
```

### Use Case 3: Real Estate Monitoring

**Configuration:**

```yaml
targets:
  seloger:
    name: "SeLoger Paris Apartments"
    url: "https://www.seloger.com/immobilier/achat/immo-paris/"
    enabled: true
    selectors:
      price: ".price"
      surface: ".surface"
      location: ".location"
      rooms: ".rooms"
```

**Pagination Handling:**

```python
def scrape_with_pagination(scraper, target_name, max_pages=5):
    all_results = []
    
    for page in range(1, max_pages + 1):
        # Update URL with page number
        url = f"{base_url}?page={page}"
        scraper.automation.navigate_to(url)
        
        # Scrape current page
        result = scraper.scrape_target(target_name)
        if result:
            all_results.append(result)
        
        # Check if next page exists
        next_button = scraper.automation.find_element(By.CSS_SELECTOR, ".next-page")
        if not next_button:
            break
    
    return all_results
```

---

## 5. Production Deployment

### Option 1: Docker Deployment

**Build Image:**

```bash
docker build -t visual-web-scraper:1.0 .
```

**Run Container:**

```bash
docker run \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/logs:/app/logs \
  -e HEADLESS=true \
  visual-web-scraper:1.0
```

**Docker Compose (with PostgreSQL):**

```yaml
version: '3.8'

services:
  scraper:
    build: .
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/scraper
    depends_on:
      - db
  
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: scraper
      POSTGRES_USER: user
      POSTGRES_PASSWORD: pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### Option 2: Scheduled Execution (Cron)

**Setup Cron Job:**

```bash
# Edit crontab
crontab -e

# Add job (runs every 6 hours)
0 */6 * * * cd /path/to/visual-web-scraper && /path/to/venv/bin/python -m src.scraper >> /path/to/logs/cron.log 2>&1
```

**Or use Python scheduling:**

```python
import schedule
import time

def job():
    scraper = VisualScraper()
    scraper.run()

# Run every 6 hours
schedule.every(6).hours.do(job)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### Option 3: Cloud Deployment (AWS Lambda)

**Lambda Handler:**

```python
# lambda_handler.py
import json
from src.scraper import VisualScraper

def lambda_handler(event, context):
    # Parse targets from event
    targets = event.get('targets', None)
    
    # Initialize scraper
    scraper = VisualScraper()
    
    # Run scraping
    results = scraper.run(targets=targets)
    
    # Upload to S3
    # boto3.client('s3').upload_file(...)
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'scraped_targets': len(results),
            'timestamp': datetime.now().isoformat()
        })
    }
```

**EventBridge Rule (scheduled):**

```json
{
  "schedule": "rate(6 hours)",
  "target": "visual-scraper-lambda"
}
```

---

## 6. Troubleshooting

### Common Issues

**Issue 1: "ChromeDriver not found"**

```bash
# Solution: Install webdriver-manager (already in requirements)
pip install webdriver-manager

# Or manually download ChromeDriver
# https://chromedriver.chromium.org/downloads
```

**Issue 2: "Tesseract not found"**

```bash
# Ubuntu
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract

# Windows - Add to PATH
set PATH=%PATH%;C:\Program Files\Tesseract-OCR
```

**Issue 3: Low OCR Accuracy**

```python
# Try image enhancement
vision = VisionEngine(config)
enhanced_img = vision.enhance_image(
    image,
    contrast=2.0,      # Increase contrast
    brightness=1.5,    # Increase brightness
    sharpness=2.0      # Sharpen text
)
result = vision.extract_text(enhanced_img)
```

**Issue 4: Element Not Found**

```python
# Strategy 1: Increase wait time
automation.wait_for_element(By.CSS_SELECTOR, ".element", timeout=30)

# Strategy 2: Scroll to element
automation.scroll_to_element(By.CSS_SELECTOR, ".element")

# Strategy 3: Use XPath instead
element = automation.find_element(By.XPATH, "//div[@class='element']")

# Strategy 4: Fallback to visual detection
screenshot = automation.take_screenshot()
template = cv2.imread("element_template.png")
bbox = vision.find_template(screenshot, template)
```

**Issue 5: Browser Crashes in Headless Mode**

```python
# Add Chrome options
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--no-sandbox")
options.add_argument("--disable-gpu")
```

---

## 7. Performance Optimization

### 1. Parallel Scraping

```python
from concurrent.futures import ThreadPoolExecutor

def scrape_parallel(targets, max_workers=5):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        results = list(executor.map(scrape_single_target, targets))
    return results
```

### 2. Cache Screenshots

```python
import hashlib

def get_cached_screenshot(url):
    cache_key = hashlib.md5(url.encode()).hexdigest()
    cache_path = f"cache/{cache_key}.png"
    
    if os.path.exists(cache_path):
        return Image.open(cache_path)
    
    # Take new screenshot
    img = automation.take_screenshot()
    img.save(cache_path)
    return img
```

### 3. Optimize OCR

```python
# Use region of interest instead of full page
roi = vision.extract_region(screenshot, x=100, y=100, width=800, height=200)
text = vision.extract_text(roi)  # Much faster than full page
```

### 4. Database Storage (instead of CSV)

```python
import psycopg2

def save_to_postgres(data):
    conn = psycopg2.connect(DATABASE_URL)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO scraped_data (target, price, location, scraped_at)
        VALUES (%s, %s, %s, %s)
    """, (data['target'], data['price'], data['location'], data['scraped_at']))
    
    conn.commit()
    conn.close()
```

### 5. Request Rate Limiting

```python
import time
from functools import wraps

def rate_limit(max_per_minute=60):
    min_interval = 60.0 / max_per_minute
    last_called = [0.0]
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            elapsed = time.time() - last_called[0]
            left_to_wait = min_interval - elapsed
            if left_to_wait > 0:
                time.sleep(left_to_wait)
            
            ret = func(*args, **kwargs)
            last_called[0] = time.time()
            return ret
        return wrapper
    return decorator

@rate_limit(max_per_minute=30)
def scrape_target(url):
    # Your scraping logic
    pass
```

---

## Next Steps

1. ✅ Understand the architecture
2. ✅ Set up development environment
3. ✅ Configure your first target
4. ✅ Run test scrape
5. 🎯 Customize for your use case
6. 🚀 Deploy to production

For Git workflow and version control, see [GIT_WORKFLOW.md](GIT_WORKFLOW.md)

---

**Questions?** Open an issue on GitHub or contact [@morganmadelaine](https://github.com/morganmadelaine)
