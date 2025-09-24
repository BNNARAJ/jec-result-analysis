# JEC Result Analysis Project

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/BNNARAJ/jec-result-analysis.svg)](https://github.com/BNNARAJ/jec-result-analysis/stargazers)
[![GitHub issues](https://img.shields.io/github/issues/BNNARAJ/jec-result-analysis.svg)](https://github.com/BNNARAJ/jec-result-analysis/issues)

An automated web scraping and analysis tool for extracting student examination results from Jabalpur Engineering College (JEC) portal.

**Author**: Prabal Pratap Singh Rathore  
**Course**: B.Tech Artificial Intelligence and Data Science  
**Roll No**: 0201AI221051

## 🎯 Project Overview

This project transforms the static, tabular JEC semester results into interactive, informative visualizations. It automates the extraction of student result data and provides comprehensive analysis capabilities.

### Key Features

- 🤖 **Automated Web Scraping** - Selenium-based automation for JEC result portal
- 🔍 **CAPTCHA Solving** - Google Cloud Vision API integration (99% accuracy)  
- 📊 **Data Processing** - Structured parsing and cleaning of result data
- 📈 **Analytics Ready** - Export to CSV/Excel for Power BI visualization
- 🛠️ **Modular Design** - Clean, maintainable Python package structure

## 🏗️ Architecture

```
Raw Data Collection → CAPTCHA Solving → Data Processing → Export → Visualization
        ↓                   ↓                ↓            ↓          ↓
   Selenium WebDriver   Vision API      Structured      CSV/Excel   Power BI
                                       StudentRecord              Dashboard
```

## 📁 Project Structure

```
jec-result-analysis/
├── src/jec_result_analysis/     # Main package
│   ├── scraper.py              # Selenium automation
│   ├── captcha.py              # Google Vision API integration  
│   ├── parser.py               # Data processing & cleaning
│   ├── analysis.py             # Statistics & export
│   └── utils/                  # Configuration & logging
├── config/                     # YAML configuration files
├── examples/                   # Usage examples
├── tests/                      # Unit tests
├── docs/                       # Documentation
└── data/                       # Output directory (gitignored)
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **Google Cloud Vision API credentials** - Place `jec_keys.json` in project root
3. **Chrome WebDriver** - Place `chromedriver.exe` in project root

### Installation

```bash
# Clone the repository
git clone https://github.com/BNNARAJ/jec-result-analysis.git
cd jec-result-analysis

# Install dependencies
pip install -r requirements.txt

# Set up credentials (see CREDENTIALS_SETUP.md)
# 1. Download ChromeDriver and place as chromedriver.exe
# 2. Get Google Cloud Vision API key and save as jec_keys.json
```

### Basic Usage

```python
from jec_result_analysis import JECScraper, CAPTCHASolver, ResultParser, ResultAnalyzer
from jec_result_analysis.utils.logging_utils import setup_logging

# Setup logging
setup_logging()

# Initialize components
scraper = JECScraper.from_config()
captcha_solver = CAPTCHASolver.from_config()
parser = ResultParser()
analyzer = ResultAnalyzer()

# Scrape results for specific roll numbers
scraper.open()
scraper.select_course()
scraper.enter_roll_and_sem("0201AI211001", "6")
scraper.solve_and_submit_captcha(captcha_solver)

# Extract and parse data
raw_data = scraper.extract_tables()
student_record = parser.parse_student_data(raw_data)

# Export to CSV
dict_data = parser.to_dict_list([student_record])
df = analyzer.to_dataframe(dict_data)
output_file = analyzer.export(df, "AI_6SEM_results")

scraper.close()
```

### Run Example Script

```bash
python examples/run_analysis.py
```

## ⚙️ Configuration

All settings are centralized in `config/config.yaml`:

```yaml
portal:
  base_url: "https://www.jecjabalpur.ac.in/exam/programselect.aspx?id=%$"
  
webdriver:
  chromedriver_path: "chromedriver.exe"
  headless: false
  
captcha:
  credentials_file: "jec_keys.json"
  max_retries: 5
  
data_processing:
  excluded_roll_numbers: [7, 11, 22, 27, 34, 43, 50, 62, 67, 68]
```

## 📊 Data Output

The tool exports structured data in CSV format compatible with Power BI:

| Student Name | Roll Number | Department | GPA | AI601-[T] | AI602-[T] | ... | Result |
|--------------|-------------|------------|-----|-----------|-----------|-----|---------|
| JOHN DOE     | 0201AI211001| AI         | 8.5 | ['A']     | ['B+']    | ... | PASS    |

## 🔧 Development

### Project Dependencies

- **selenium** - Web automation
- **google-cloud-vision** - CAPTCHA solving  
- **pandas** - Data manipulation
- **PyYAML** - Configuration management

### Running Tests

```bash
pytest tests/
```

### Code Quality

```bash
# Format code
black src/

# Check style
flake8 src/

# Sort imports  
isort src/
```

## 🚧 Current Limitations

1. **Data Availability** - Only current semester results accessible
2. **Missing Roll Numbers** - Gaps in roll number sequences cause issues
3. **Rate Limiting** - No built-in request throttling

## 🔮 Future Enhancements

- [ ] MySQL database integration
- [ ] Automated trend analysis across semesters  
- [ ] Department-wise performance comparisons
- [ ] Enhanced error handling for missing roll numbers
- [ ] REST API for result queries

## 📄 Migration Notes

This restructured version replaces the previous scattered Jupyter notebooks:

- ❌ `clean code.ipynb` → ✅ Modular Python package
- ❌ Hardcoded values → ✅ YAML configuration
- ❌ No error handling → ✅ Comprehensive logging
- ❌ Copy-paste workflow → ✅ Reusable classes

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📜 License

MIT License - See `LICENSE` file for details.

## 🙋‍♂️ Support

For questions or issues:
1. Check the documentation in `docs/`
2. Review existing issues
3. Create a new issue with detailed information

---

**Note**: This project is for educational purposes. Ensure compliance with JEC's terms of service when using automated tools.