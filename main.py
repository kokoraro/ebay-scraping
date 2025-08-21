"""
Main execution script for eBay Scraping & Data Management System
"""

import logging
import pandas as pd
import yaml
from pathlib import Path
from src.processors.keyword_processor import KeywordProcessor

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ebay_scraping.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def load_config():
    """Load configuration from YAML files"""
    try:
        with open('config/settings.yaml', 'r') as f:
            settings = yaml.safe_load(f)
        
        with open('config/credentials.yaml', 'r') as f:
            credentials = yaml.safe_load(f)
            
        return settings, credentials
    except FileNotFoundError as e:
        logger.error(f"Configuration file not found: {e}")
        return None, None

def main():
    """Main execution function"""
    try:
        logger.info("Starting eBay Scraping & Data Management System")
        
        # Load configuration
        settings, credentials = load_config()
        if not settings or not credentials:
            logger.error("Failed to load configuration. Please check config files.")
            return
        
        # Initialize keyword processor
        processor = KeywordProcessor()
        
        # Try to initialize Terapeak scraper
        try:
            from src.scrapers.terapeak_scraper import TerapeakScraper
            
            scraper = TerapeakScraper(
                headless=settings['terapeak']['headless'],
                timeout=settings['terapeak']['timeout']
            )
            
            # Setup driver
            logger.info("Setting up Chrome driver...")
            scraper.setup_driver()
            
            # Login to Terapeak
            username = credentials['terapeak']['username']
            password = credentials['terapeak']['password']
            
            if username == "your_terapeak_username" or password == "your_terapeak_password":
                logger.warning("Please update your credentials in config/credentials.yaml")
                logger.info("Skipping login for demo purposes...")
            else:
                logger.info("Attempting to login to Terapeak...")
                if not scraper.login(username, password):
                    logger.error("Failed to login to Terapeak")
                    return
                    
        except ImportError as e:
            logger.error(f"Failed to import TerapeakScraper: {e}")
            logger.info("Running in demo mode without web scraping...")
            scraper = None
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            logger.info("ChromeDriver not found or not properly configured.")
            logger.info("Please install ChromeDriver and add it to your PATH.")
            logger.info("Running in demo mode without web scraping...")
            scraper = None
        
        # Demo: Create sample data for keyword processing
        logger.info("Creating sample data for demonstration...")
        sample_data = pd.DataFrame({
            'Title': [
                'Vintage Sony Walkman Cassette Player',
                'Sony Walkman Cassette Player Vintage',
                'Original Sony Walkman Portable Player',
                'Nintendo Switch Console Gaming',
                'Nintendo Switch Gaming Console New',
                'Gaming Console Nintendo Switch',
                'iPhone 14 Pro Max 256GB Unlocked',
                'Apple iPhone 14 Pro Max 256GB',
                'Samsung Galaxy S23 Ultra 512GB',
                'Galaxy S23 Ultra Samsung 512GB'
            ]
        })
        
        # Process keywords and find duplicates
        logger.info("Processing keywords and finding duplicates...")
        duplicates = processor.find_duplicate_keywords(sample_data, 'Title')
        
        # Display results
        logger.info(f"Found {len(duplicates)} potential duplicate keyword groups:")
        for i, match in enumerate(duplicates[:5], 1):  # Show first 5 results
            logger.info(f"{i}. Keyword: '{match.keyword}' - Similar: {match.similar_keywords[:3]}")
        
        # Show keyword extraction
        logger.info("\nExtracting keywords from titles...")
        all_titles = sample_data['Title'].tolist()
        extracted_keywords = processor.extract_keywords_from_titles(all_titles)
        logger.info(f"Extracted {len(extracted_keywords)} unique keywords")
        logger.info(f"Sample keywords: {extracted_keywords[:10]}")
        
        logger.info("System execution completed successfully")
        
        if scraper is None:
            logger.info("\n=== SETUP INSTRUCTIONS ===")
            logger.info("To enable full web scraping functionality:")
            logger.info("1. Install ChromeDriver: https://chromedriver.chromium.org/downloads")
            logger.info("2. Add ChromeDriver to your system PATH")
            logger.info("3. Update credentials in config/credentials.yaml")
            logger.info("4. Run: python main.py")
        
    except Exception as e:
        logger.error(f"System execution failed: {str(e)}")
        raise
    finally:
        if 'scraper' in locals() and scraper is not None:
            scraper.close()

if __name__ == "__main__":
    main()
