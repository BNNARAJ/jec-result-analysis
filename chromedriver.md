# ChromeDriver Setup

This project requires ChromeDriver to automate web browsing. 

## Download Instructions

1. Visit: https://chromedriver.chromium.org/
2. Download the version compatible with your Chrome browser
3. Extract `chromedriver.exe` to this project root directory
4. The file should be located at: `./chromedriver.exe`

## Version Compatibility

- Check your Chrome version: `chrome://version/`
- Download matching ChromeDriver version
- Place the executable in the project root

## Alternative Setup

You can also use WebDriver Manager to automatically manage ChromeDriver:

```bash
pip install webdriver-manager
```

Then modify the scraper configuration to use automatic driver management.

---

**Note**: The actual `chromedriver.exe` file is not included in this repository for size reasons and because different users may need different versions.