# 🤖 Visual Web Scraper

**Intelligent web scraping tool using computer vision to extract data from visual interfaces without APIs**

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Selenium](https://img.shields.io/badge/Selenium-4.16-green.svg)](https://www.selenium.dev/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.9-red.svg)](https://opencv.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Visual Scraper Demo](docs/images/demo.gif)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Key Features](#key-features)
- [Business Use Cases](#business-use-cases)
- [Technical Architecture](#technical-architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Development](#development)
- [Roadmap](#roadmap)

---

## 🎯 Overview

Visual Web Scraper is a production-ready data extraction tool that combines **browser automation**, **computer vision**, and **OCR** to scrape data from websites that don't provide APIs. Unlike traditional scrapers, it can extract data from:

- Dynamic dashboards and charts
- Password-protected interfaces  
- Legacy systems without structured HTML
- Visual elements (images, canvases, SVGs)
- Pages with anti-scraping measures

**Perfect for Data Engineers** who need to collect data from sources where traditional scraping fails.

---

## ✨ Key Features

### 🔍 Computer Vision Powered
- **OCR (Optical Character Recognition)** - Extract text from images using Tesseract or EasyOCR
- **Template Matching** - Detect and locate UI elements visually
- **Pixel Detection** - Identify elements by color/position when selectors fail
- **Image Preprocessing** - Enhance screenshot quality for better OCR accuracy

### 🤖 Intelligent Automation
- **Headless Browser Support** - Run in production without GUI (Chrome/Firefox)
- **Smart Element Detection** - Multiple fallback strategies for finding elements
- **Mouse/Keyboard Control** - PyAutoGUI integration for complex interactions
- **Retry Logic** - Automatic retry with exponential backoff

### 📊 Data Processing Pipeline
- **Price Parsing** - Handle multiple currency formats (EUR, USD, GBP)
- **Number Extraction** - Parse numbers with various decimal/thousand separators
- **Date Parsing** - Flexible date format detection
- **Data Validation** - Ensure scraped data quality
- **Export Formats** - CSV, JSON, Parquet support

### ☁️ Production-Ready
- **Docker Support** - Containerized deployment
- **Logging System** - Comprehensive logging with Loguru
- **Error Handling** - Graceful failure recovery
- **Configurable** - YAML-based configuration
- **Testable** - Unit tests with pytest

---

## 💼 Business Use Cases

### 1. Real Estate Price Monitoring
**Problem:** Track property prices across multiple listing sites without APIs  
**Solution:** Visual scraper extracts prices, locations, and property details from search results

**Impact:**
- Automated daily price tracking for 1000+ properties
- Competitive analysis dashboard updated in real-time
- 80% reduction in manual data collection time

### 2. Financial Market Data
**Problem:** Aggregate stock prices and market data from financial dashboards  
**Solution:** OCR-based extraction of ticker prices, volume, and percentage changes

**Impact:**
- Real-time market monitoring across 50+ data sources
- Historical price database for backtesting strategies
- Alternative data source when official APIs are rate-limited

### 3. Legacy System Integration
**Problem:** Extract data from internal dashboards that don't provide export functionality  
**Solution:** Automated screenshot capture and OCR to digitize visual reports

**Impact:**
- Integration of legacy systems into modern data warehouse
- Audit trail of historical dashboard states
- Compliance reporting automation

---

## 🏗️ Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Visual Web Scraper                       │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
   ┌────▼────┐        ┌────▼────┐        ┌────▼────┐
   │ Browser │        │ Computer│        │  Data   │
   │Automation│        │ Vision  │        │Processor│
   │(Selenium)│        │ (OCR)   │        │ (Pandas)│
   └─────────┘        └─────────┘        └─────────┘
        │                   │                   │
        │                   │                   │
   ┌────▼────────────────────▼───────────────────▼────┐
   │           Data Pipeline & Storage                │
   │  Screenshots → OCR → Parse → Clean → Export      │
   └──────────────────────────────────────────────────┘
                            │
                    ┌───────┴────────┐
                    │                │
              ┌─────▼─────┐    ┌────▼─────┐
              │ CSV/JSON  │    │  Cloud   │
              │  Files    │    │ Storage  │
              └───────────┘    └──────────┘
```

**Data Flow:**
1. **Navigation** - Selenium navigates to target URL
2. **Screenshot** - Capture full page or specific region
3. **OCR Extraction** - Tesseract/EasyOCR extracts text from images
4. **Element Detection** - Find data using CSS selectors + computer vision fallback
5. **Data Parsing** - Parse prices, numbers, dates with regex
6. **Validation** - Check data quality and completeness
7. **Export** - Save to CSV/JSON with timestamp

---

## 🚀 Installation

### Prerequisites
- Python 3.11+
- Chrome browser (for Selenium)
- Tesseract OCR (optional, for better OCR)

### Option 1: Local Installation

```bash
# Clone repository
git clone https://github.com/morganmadelaine/visual-web-scraper.git
cd visual-web-scraper

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Tesseract (optional but recommended)
# Ubuntu/Debian:
sudo apt-get install tesseract-ocr tesseract-ocr-eng tesseract-ocr-fra

# macOS:
brew install tesseract tesseract-lang

# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
```

### Option 2: Docker Deployment

```bash
# Build image
docker build -t visual-web-scraper .

# Run container
docker run -v $(pwd)/data:/app/data visual-web-scraper
```

---

## ⚡ Quick Start

### 1. Configure Targets

Edit `config/config.yaml` to define your scraping targets:

```yaml
targets:
  my_website:
    name: "My Target Website"
    url: "https://example.com/prices"
    enabled: true
    selectors:
      price: ".product-price"
      title: "h1.product-title"
```

### 2. Run Scraper

```bash
# Scrape all enabled targets
python -m src.scraper

# Scrape specific targets
python -m src.scraper --targets real_estate stock_market

# Run in headless mode (no browser window)
# Edit config.yaml: browser.headless: true
python -m src.scraper
```

### 3. Check Results

```bash
# Screenshots saved to
ls data/raw/

# Processed data saved to
ls data/processed/
```

---

## ⚙️ Configuration

### Browser Settings

```yaml
browser:
  type: "chrome"          # chrome, firefox, edge
  headless: false         # true for production
  window_size: [1920, 1080]
  user_agent: "Mozilla/5.0 ..."
```

### OCR Settings

```yaml
ocr:
  engine: "tesseract"     # tesseract or easyocr
  languages: ["eng", "fra"]
  confidence_threshold: 60
  preprocessing:
    grayscale: true
    threshold: true
    denoise: true
```

### Data Processing

```yaml
data:
  output_format: "csv"    # csv, json, parquet
  number_parsing:
    decimal_separator: ","
    thousands_separator: " "
```

See [config/config.yaml](config/config.yaml) for full configuration options.

---

## 📚 Usage Examples

### Example 1: Scrape Real Estate Prices

```python
from src.scraper import VisualScraper

# Initialize scraper
scraper = VisualScraper("config/config.yaml")

# Scrape single target
result = scraper.scrape_target("real_estate")

# Access extracted data
print(f"Price: {result['price_value']} {result['currency']}")
print(f"Location: {result['location']}")
```

### Example 2: Custom Data Processing

```python
from src.data_processor import DataProcessor

processor = DataProcessor(config)

# Parse price
price_data = processor.parse_price("1 234 567,89 €")
# {'value': 1234567.89, 'currency': 'EUR'}

# Parse percentage
change = processor.parse_percentage("+2.5%")
# 2.5
```

### Example 3: Computer Vision Only

```python
from src.vision import VisionEngine
from PIL import Image

vision = VisionEngine(config)

# Load image
img = Image.open("screenshot.png")

# Extract text with OCR
result = vision.extract_text(img)
print(result['text'])
print(f"Confidence: {result['confidence']}")
```

---

## 📁 Project Structure

```
visual-web-scraper/
├── src/
│   ├── __init__.py
│   ├── scraper.py           # Main orchestrator
│   ├── vision.py            # Computer vision & OCR
│   ├── automation.py        # Browser automation
│   └── data_processor.py    # Data parsing & export
├── config/
│   └── config.yaml          # Configuration file
├── data/
│   ├── raw/                 # Screenshots
│   └── processed/           # Exported data (CSV/JSON)
├── tests/
│   └── test_scraper.py      # Unit tests
├── notebooks/
│   └── demo.ipynb           # Jupyter demo
├── docs/
│   ├── IMPLEMENTATION_GUIDE.md
│   └── GIT_WORKFLOW.md
├── requirements.txt
├── Dockerfile
├── .gitignore
└── README.md
```

---

## 🛠️ Tech Stack

**Core Technologies:**
- **Python 3.11+** - Main programming language
- **Selenium 4.16** - Browser automation
- **OpenCV 4.9** - Computer vision operations
- **Tesseract OCR** - Text extraction from images
- **Pillow (PIL)** - Image processing

**Data Processing:**
- **Pandas 2.1** - Data manipulation and analysis
- **NumPy 1.26** - Numerical operations
- **PyYAML** - Configuration management

**Automation:**
- **PyAutoGUI** - Mouse/keyboard control
- **Loguru** - Advanced logging

**Development:**
- **Pytest** - Unit testing
- **Black, Flake8, isort** - Code quality tools
- **MyPy** - Static type checking
- **Docker** - Containerization

---

## 👨‍💻 Development

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test
pytest tests/test_scraper.py::TestDataProcessor::test_parse_price -v
```

### Code Quality

```bash
# Format code
black src/ tests/

# Sort imports
isort src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### Adding New Targets

1. Edit `config/config.yaml`:
```yaml
targets:
  new_target:
    name: "New Target"
    url: "https://example.com"
    enabled: true
    selectors:
      field1: ".selector1"
```

2. Add processing logic in `scraper.py`:
```python
def _process_extracted_data(self, raw_data, target_name):
    if target_name == "new_target":
        # Custom processing logic
        pass
```

---

## Known Limitations

- SeLoger.com uses dynamically generated CSS classes that change on each deployment
- For production use with SeLoger, OCR-based extraction is recommended
- Demo with stable selectors: see `books_example` target

---

## 🗺️ Roadmap

### Version 2.0 (Q2 2026)
- [ ] REST API for scraping requests
- [ ] Real-time scraping dashboard
- [ ] Parallel scraping with multiprocessing
- [ ] Cloud deployment (AWS Lambda, GCP Cloud Functions)
- [ ] Database storage (PostgreSQL, MongoDB)

### Version 2.1 (Q3 2026)
- [ ] ML-based element detection
- [ ] CAPTCHA solving integration
- [ ] Proxy rotation support
- [ ] Rate limiting and request throttling
- [ ] Webhook notifications

### Future Enhancements
- Advanced anti-detection techniques
- Browser fingerprinting evasion
- JavaScript rendering optimization
- Distributed scraping with Kubernetes

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Inspired by the need for robust data collection in modern data engineering
- Built with best practices from enterprise web scraping projects
- Computer vision techniques adapted from production ML systems

---

## 👤 Author

**Morgan Madelaine**  
Analytics Engineer | Finance × Data Science  

[![LinkedIn](https://img.shields.io/badge/-LinkedIn-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/morgan-madelaine-pro/)
[![GitHub](https://img.shields.io/badge/-GitHub-181717?style=flat&logo=github)](https://github.com/morganmadelaine)
[![Email](https://img.shields.io/badge/-Email-EA4335?style=flat&logo=gmail&logoColor=white)](mailto:morgan.madelaine1@gmail.com)

---

## 📞 Support

For questions or issues:
1. Check the [Implementation Guide](docs/IMPLEMENTATION_GUIDE.md)
2. Review [existing issues](https://github.com/morganmadelaine/visual-web-scraper/issues)
3. Open a new issue with detailed description

---

**⭐ If you find this project useful, please give it a star! ⭐**
