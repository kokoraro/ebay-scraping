"""
Demo version of main script - doesn't require ChromeDriver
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
    """Main execution function - Demo version without Chrome"""
    try:
        logger.info("Starting eBay Scraping & Data Management System (Demo Mode)")
        
        # Load configuration
        settings, credentials = load_config()
        if not settings or not credentials:
            logger.error("Failed to load configuration. Please check config files.")
            return
        
        # Initialize keyword processor
        processor = KeywordProcessor()
        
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
        for i, match in enumerate(duplicates[:10], 1):  # Show first 10 results
            logger.info(f"{i}. Keyword: '{match.keyword}' - Similar: {match.similar_keywords[:3]}")
        
        # Show keyword extraction
        logger.info("\nExtracting keywords from titles...")
        all_titles = sample_data['Title'].tolist()
        extracted_keywords = processor.extract_keywords_from_titles(all_titles)
        logger.info(f"Extracted {len(extracted_keywords)} unique keywords")
        logger.info(f"Sample keywords: {extracted_keywords[:10]}")
        
        logger.info("Demo execution completed successfully!")
        logger.info("To use full functionality, install ChromeDriver and update credentials.")
        
    except Exception as e:
        logger.error(f"Demo execution failed: {str(e)}")
        raise

if __name__ == "__main__":
    main()
