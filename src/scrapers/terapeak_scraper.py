"""
Terapeak Scraper Module
Handles all Terapeak data extraction including login, search, and data parsing
"""

import time
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd

@dataclass
class TerapeakData:
    """Data structure for Terapeak search results"""
    keyword: str
    avg_sold_price: float
    avg_shipping: float
    total_sold: int
    item_sold: int
    date: str
    last_sold: str
    title: str
    item_number: str

class TerapeakScraper:
    """Main class for Terapeak scraping operations"""
    
    def __init__(self, headless: bool = True, timeout: int = 30):
        self.headless = headless
        self.timeout = timeout
        self.driver = None
        self.logger = logging.getLogger(__name__)
        
    def setup_driver(self) -> None:
        """Initialize Chrome driver with appropriate options"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(10)
        
    def login(self, username: str, password: str) -> bool:
        """
        Login to Terapeak with provided credentials
        
        Args:
            username: Terapeak username/email
            password: Terapeak password
            
        Returns:
            bool: True if login successful, False otherwise
        """
        try:
            self.logger.info("Attempting to login to Terapeak...")
            self.driver.get("https://www.ebay.com/sh/research/overview")
            
            # Wait for login form and enter credentials
            username_field = WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.ID, "userid"))
            )
            username_field.send_keys(username)
            
            password_field = self.driver.find_element(By.ID, "pass")
            password_field.send_keys(password)
            
            # Click login button
            login_button = self.driver.find_element(By.ID, "sgnBt")
            login_button.click()
            
            # Wait for successful login
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='research-overview']"))
            )
            
            self.logger.info("Successfully logged in to Terapeak")
            return True
            
        except TimeoutException:
            self.logger.error("Login timeout - check credentials or network")
            return False
        except Exception as e:
            self.logger.error(f"Login failed: {str(e)}")
            return False
    
    def search_keyword(self, keyword: str, category: Optional[str] = None) -> List[TerapeakData]:
        """
        Search for a keyword in Terapeak and extract data
        
        Args:
            keyword: Search keyword
            category: Optional category filter
            
        Returns:
            List[TerapeakData]: List of extracted data
        """
        try:
            self.logger.info(f"Searching for keyword: {keyword}")
            
            # Navigate to research page
            self.driver.get("https://www.ebay.com/sh/research/overview")
            time.sleep(2)
            
            # Enter search keyword
            search_box = WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='search-input']"))
            )
            search_box.clear()
            search_box.send_keys(keyword)
            
            # Click search button
            search_button = self.driver.find_element(By.CSS_SELECTOR, "[data-testid='search-button']")
            search_button.click()
            
            # Wait for results to load
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-testid='research-results']"))
            )
            
            # Extract data from results
            return self._extract_search_results()
            
        except Exception as e:
            self.logger.error(f"Search failed for keyword '{keyword}': {str(e)}")
            return []
    
    def _extract_search_results(self) -> List[TerapeakData]:
        """Extract data from search results page"""
        results = []
        
        try:
            # Find all result items
            result_items = self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='research-item']")
            
            for item in result_items:
                try:
                    data = TerapeakData(
                        keyword=self._extract_text(item, "[data-testid='item-title']"),
                        avg_sold_price=self._extract_price(item, "[data-testid='avg-sold-price']"),
                        avg_shipping=self._extract_price(item, "[data-testid='avg-shipping']"),
                        total_sold=self._extract_number(item, "[data-testid='total-sold']"),
                        item_sold=self._extract_number(item, "[data-testid='item-sold']"),
                        date=self._extract_text(item, "[data-testid='date']"),
                        last_sold=self._extract_text(item, "[data-testid='last-sold']"),
                        title=self._extract_text(item, "[data-testid='item-title']"),
                        item_number=self._extract_text(item, "[data-testid='item-number']")
                    )
                    results.append(data)
                    
                except Exception as e:
                    self.logger.warning(f"Failed to extract item data: {str(e)}")
                    continue
                    
        except Exception as e:
            self.logger.error(f"Failed to extract search results: {str(e)}")
            
        return results
    
    def _extract_text(self, element, selector: str) -> str:
        """Extract text from element using selector"""
        try:
            return element.find_element(By.CSS_SELECTOR, selector).text.strip()
        except NoSuchElementException:
            return ""
    
    def _extract_price(self, element, selector: str) -> float:
        """Extract price from element using selector"""
        try:
            text = self._extract_text(element, selector)
            # Remove currency symbols and convert to float
            return float(text.replace('$', '').replace(',', ''))
        except (ValueError, NoSuchElementException):
            return 0.0
    
    def _extract_number(self, element, selector: str) -> int:
        """Extract number from element using selector"""
        try:
            text = self._extract_text(element, selector)
            return int(text.replace(',', ''))
        except (ValueError, NoSuchElementException):
            return 0
    
    def batch_search(self, keywords: List[str]) -> Dict[str, List[TerapeakData]]:
        """
        Perform batch search for multiple keywords
        
        Args:
            keywords: List of keywords to search
            
        Returns:
            Dict[str, List[TerapeakData]]: Results organized by keyword
        """
        results = {}
        
        for keyword in keywords:
            self.logger.info(f"Processing keyword: {keyword}")
            keyword_results = self.search_keyword(keyword)
            results[keyword] = keyword_results
            
            # Add delay between searches to avoid rate limiting
            time.sleep(2)
            
        return results
    
    def export_to_dataframe(self, results: Dict[str, List[TerapeakData]]) -> pd.DataFrame:
        """Convert results to pandas DataFrame"""
        data = []
        
        for keyword, keyword_results in results.items():
            for result in keyword_results:
                data.append({
                    'Keyword': result.keyword,
                    'AvgSoldPrice': result.avg_sold_price,
                    'AvgShipping': result.avg_shipping,
                    'TotalSold': result.total_sold,
                    'ItemSold': result.item_sold,
                    'Date': result.date,
                    'LastSold': result.last_sold,
                    'Title': result.title,
                    'ItemNumber': result.item_number
                })
        
        return pd.DataFrame(data)
    
    def close(self) -> None:
        """Close the browser driver"""
        if self.driver:
            self.driver.quit()
            self.logger.info("Browser driver closed")
