# 🔑 Credentials Setup Guide

This project requires Google Cloud Vision API credentials for CAPTCHA solving.

## Google Cloud Vision API Setup

### Step 1: Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the **Vision API**

### Step 2: Create Service Account
1. Navigate to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Give it a name (e.g., "jec-result-scraper")
4. Assign role: **Project** → **Editor** (or **Vision API User**)

### Step 3: Generate Key
1. Click on the created service account
2. Go to **Keys** tab
3. Click **Add Key** → **Create New Key**
4. Choose **JSON** format
5. Download the file

### Step 4: Setup Credentials File
1. Rename the downloaded JSON file to `jec_keys.json`
2. Place it in the project root directory
3. The file should be located at: `./jec_keys.json`

## Alternative: Environment Variable
Instead of using a JSON file, you can set the environment variable:
```bash
set GOOGLE_APPLICATION_CREDENTIALS=path\to\your\credentials.json
```

## Security Notes
- ⚠️ **Never commit credentials to version control**
- ✅ The `jec_keys.json` file is already in `.gitignore`
- ✅ Use `jec_keys.json.example` as a template
- ✅ Keep your credentials secure and private

## Verification
Test your setup:
```python
from jec_result_analysis import CAPTCHASolver
solver = CAPTCHASolver.from_config()
print("✅ Credentials working!")
```

---

**📋 Required Files:**
- `jec_keys.json` - Your Google Cloud service account key
- `chromedriver.exe` - Chrome WebDriver executable

Both files are gitignored for security but required for the application to run.