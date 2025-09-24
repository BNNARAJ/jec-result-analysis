# JEC Result Analysis Project - Asset Map

## Project Overview
**Author**: Prabal Pratap Singh Rathore  
**Course**: B.Tech Artificial Intelligence and Data Science  
**Roll No**: 0201AI221051  
**Objective**: Transform static JEC semester results into interactive, informative visualizations

## Current Asset Inventory

### 📁 Jupyter Notebooks
1. **clean code.ipynb** - Main production notebook
   - **Purpose**: Complete automated scraping workflow
   - **Key Functions**:
     - Selenium WebDriver setup with ChromeDriver
     - Google Cloud Vision API CAPTCHA solving
     - Result extraction from JEC portal
     - Data processing and CSV export
   - **Dependencies**: 
     - `chromedriver.exe` 
     - `jec_keys.json` (Google Cloud credentials)
   - **Global Variables**: `main_nested_list`, roll number ranges

2. **logic building code.ipynb** - Development/testing notebook
   - **Purpose**: Step-by-step logic development
   - **Key Functions**: Same as clean code but with debugging outputs
   - **Status**: Contains experimental code and error outputs

3. **Manual.ipynb** - Manual testing notebook
   - **Purpose**: Manual result extraction testing
   - **Contains**: Sample data extraction results from CE department

### 📁 Data Files
- **AI21(6TH SEM).csv** - Processed AI department 6th semester results
- **AIDS cleaned.xlsx** - Cleaned dataset
- **results.py.txt** - Raw text output
- **filename.csv** - Additional data export

### 📁 Configuration & Credentials
- **jec_keys.json** - Google Cloud Vision API credentials
- **chromedriver.exe** - Selenium WebDriver binary
- **chromedriver-win64.zip** - WebDriver archive

### 📁 Visualization & Analysis
- **FS.pbix** - Power BI dashboard file
- **Data Modeling PowerBi/testsql.sql** - Database schema (unrelated to JEC project)

### 📁 Documentation & Media
- **JEC_Result_Analysis_Project_Report.pdf** - Complete project documentation
- **PROJECT VIDEO.mp4** - Project demonstration
- **c.jpg** - CAPTCHA image (temporary file)
- **Empty rolls details.docx** - Missing roll numbers documentation

### 📁 Machine Learning
- **model.h5** - Trained model file (purpose unclear from current analysis)

## Functional Component Mapping

### 🔧 Web Scraping Components
- **Location**: `clean code.ipynb` cells 1-8
- **Technologies**: Selenium WebDriver, ChromeDriver
- **Target**: `https://www.jecjabalpur.ac.in/exam/programselect.aspx?id=%$`
- **Functions**:
  - Browser automation and navigation
  - Form filling (roll number, semester selection)
  - Result page data extraction

### 🔍 CAPTCHA Solving Components
- **Location**: `clean code.ipynb` cells 2-4
- **Technology**: Google Cloud Vision API
- **Functions**:
  - Image download (`recapt()` function)
  - Vision API text extraction
  - CAPTCHA form submission
- **Accuracy**: 99% (as stated in report)

### 🧹 Data Processing & Cleaning
- **Location**: `clean code.ipynb` cells 9-15
- **Technology**: Pandas, Python list operations
- **Functions**:
  - HTML table parsing (`Extract_Result_table()`)
  - Data structure conversion
  - Column selection and filtering
  - Duplicate removal

### 💾 Data Persistence
- **Location**: `clean code.ipynb` final cells
- **Current Format**: CSV/Excel
- **Future Plan**: MySQL database (as mentioned in report)
- **Output**: Structured student result data

### 📊 Analysis & Visualization
- **Tool**: Microsoft Power BI
- **Features**: 
  - Interactive filtering
  - GPA trend analysis
  - Department-wise performance
  - Individual student records
- **File**: `FS.pbix`

## Technical Architecture (Current State)

### Data Flow
1. **Input**: Roll number ranges, semester selection
2. **Scraping**: Selenium automation → JEC portal
3. **CAPTCHA**: Image extraction → Vision API → Text input
4. **Extraction**: HTML parsing → List structures
5. **Processing**: Data cleaning → DataFrame operations
6. **Export**: CSV generation → Power BI consumption
7. **Visualization**: Interactive dashboards

### Key Challenges Identified
1. **Missing Roll Numbers**: Gaps in sequence cause automation failures
2. **Data Availability**: Only current semester accessible
3. **Code Organization**: Logic scattered across notebooks
4. **Error Handling**: Limited exception management
5. **Configuration**: Hardcoded values throughout

### Dependencies
```
selenium==4.x
google-cloud-vision
pandas
urllib
PIL (Pillow)
keras-ocr (attempted)
```

## Restructuring Priorities
1. **High**: Modularize scraping logic
2. **High**: Centralize configuration
3. **Medium**: Implement proper error handling
4. **Medium**: Add logging framework
5. **Low**: Database integration
6. **Low**: Advanced analytics