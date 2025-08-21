# eBay Scraping Project Setup Guide

## ✅ Current Status: WORKING

The project is now working! You can run it in demo mode to test the keyword processing functionality.

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Project
```bash
python main.py
```

This will run the project in demo mode, showing keyword processing functionality.

## Full Setup for Web Scraping

### 1. Install ChromeDriver

**Windows:**
1. Download ChromeDriver from: https://chromedriver.chromium.org/downloads
2. Extract the `chromedriver.exe` file
3. Add the folder containing `chromedriver.exe` to your system PATH
   - Or place `chromedriver.exe` in the project directory

**Alternative (using Chocolatey):**
```bash
choco install chromedriver
```

**Alternative (using winget):**
```bash
winget install chromedriver
```

### 2. Update Credentials

Edit `config/credentials.yaml`:
```yaml
terapeak:
  username: "your_actual_terapeak_username"
  password: "your_actual_terapeak_password"
```

### 3. Test Full Functionality
```bash
python main.py
```

## Project Structure

```
ebay-scraping/
├── main.py                    # Main execution script
├── main_demo.py              # Demo version (no ChromeDriver needed)
├── requirements.txt          # Python dependencies
├── config/
│   ├── settings.yaml         # Main configuration
│   └── credentials.yaml      # Credentials (update this!)
├── src/
│   ├── scrapers/
│   │   └── terapeak_scraper.py  # eBay Terapeak scraping
│   └── processors/
│       └── keyword_processor.py  # Keyword analysis
└── data/
    ├── exports/              # Generated files
    ├── images/               # Downloaded images
    └── templates/            # CSV templates
```

## Features

### ✅ Working Features
- **Keyword Processing**: Extract and analyze keywords from product titles
- **Duplicate Detection**: Find similar keywords using fuzzy matching
- **Configuration Management**: YAML-based settings
- **Logging**: Comprehensive logging system
- **Error Handling**: Graceful error handling and fallbacks

### 🔄 Partially Implemented
- **Terapeak Scraping**: Basic structure ready, needs credentials
- **Data Export**: Framework exists, needs implementation
- **Google Sheets Integration**: Structure ready, needs setup

### 📋 Planned Features
- eBay price analysis
- Image downloading
- Complete data export workflows
- GUI interface

## Troubleshooting

### Common Issues

**1. ChromeDriver not found**
```
Error: Failed to setup Chrome driver
```
**Solution**: Install ChromeDriver and add to PATH

**2. Missing dependencies**
```
ModuleNotFoundError: No module named 'pandas'
```
**Solution**: Run `pip install -r requirements.txt`

**3. Configuration files missing**
```
Configuration file not found
```
**Solution**: The config files are created automatically. Check if they exist in the `config/` folder.

**4. Credentials not updated**
```
Please update your credentials in config/credentials.yaml
```
**Solution**: Edit `config/credentials.yaml` with your actual Terapeak credentials

### Performance Tips

1. **Use headless mode** for faster execution (already enabled by default)
2. **Adjust timeout settings** in `config/settings.yaml` if needed
3. **Monitor log files** in `ebay_scraping.log` for debugging

## Development

### Running Tests
```bash
pytest tests/
```

### Code Formatting
```bash
black src/
flake8 src/
```

### Adding New Features
1. Create new modules in appropriate `src/` subdirectories
2. Update `main.py` to include new functionality
3. Add configuration options to `config/settings.yaml`
4. Update this documentation

## Support

If you encounter issues:
1. Check the log file: `ebay_scraping.log`
2. Verify ChromeDriver installation
3. Ensure all dependencies are installed
4. Check configuration files are properly formatted

## Next Steps

1. **Update credentials** in `config/credentials.yaml`
2. **Install ChromeDriver** for full web scraping
3. **Test with real data** from Terapeak
4. **Implement additional features** as needed

The project is ready for use and development!
