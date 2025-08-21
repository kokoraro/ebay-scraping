"""
Keyword Processing Module
Handles duplicate detection, keyword extraction, and data analysis
"""

import re
import logging
from typing import List, Dict, Set, Tuple
from collections import defaultdict
from fuzzywuzzy import fuzz, process
import pandas as pd
from dataclasses import dataclass

@dataclass
class KeywordMatch:
    """Represents a keyword match with similarity score"""
    keyword: str
    similar_keywords: List[str]
    similarity_score: float
    frequency: int

class KeywordProcessor:
    """Main class for keyword processing and duplicate detection"""
    
    def __init__(self, similarity_threshold: float = 80.0):
        self.similarity_threshold = similarity_threshold
        self.logger = logging.getLogger(__name__)
        
    def extract_keywords_from_titles(self, titles: List[str]) -> List[str]:
        """
        Extract meaningful keywords from product titles
        
        Args:
            titles: List of product titles
            
        Returns:
            List[str]: Extracted keywords
        """
        keywords = set()
        
        for title in titles:
            # Clean and normalize title
            cleaned_title = self._clean_title(title)
            
            # Extract potential keywords
            title_keywords = self._extract_keywords(cleaned_title)
            keywords.update(title_keywords)
            
        return list(keywords)
    
    def _clean_title(self, title: str) -> str:
        """Clean and normalize product title"""
        # Remove special characters and extra spaces
        cleaned = re.sub(r'[^\w\s-]', ' ', title)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        return cleaned.strip().lower()
    
    def _extract_keywords(self, title: str) -> List[str]:
        """Extract meaningful keywords from title"""
        # Split into words
        words = title.split()
        
        # Filter out common stop words and short words
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
            'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
            'should', 'may', 'might', 'must', 'can', 'new', 'used', 'brand',
            'original', 'genuine', 'authentic', 'free', 'shipping'
        }
        
        keywords = []
        for word in words:
            # Skip stop words and words shorter than 3 characters
            if word not in stop_words and len(word) >= 3:
                keywords.append(word)
                
        return keywords
    
    def find_duplicate_keywords(self, data: pd.DataFrame, title_column: str = 'Title') -> List[KeywordMatch]:
        """
        Find duplicate keywords based on title similarity
        
        Args:
            data: DataFrame containing product data
            title_column: Name of the column containing titles
            
        Returns:
            List[KeywordMatch]: List of keyword matches with similarity scores
        """
        titles = data[title_column].dropna().tolist()
        keyword_matches = []
        
        # Group titles by extracted keywords
        keyword_groups = defaultdict(list)
        
        for title in titles:
            keywords = self.extract_keywords_from_titles([title])
            for keyword in keywords:
                keyword_groups[keyword].append(title)
        
        # Find similar keywords using fuzzy matching
        all_keywords = list(keyword_groups.keys())
        
        for keyword in all_keywords:
            # Find similar keywords
            similar_keywords = process.extract(
                keyword, 
                all_keywords, 
                limit=10, 
                scorer=fuzz.token_sort_ratio
            )
            
            # Filter by similarity threshold
            high_similarity = [
                (kw, score) for kw, score in similar_keywords 
                if score >= self.similarity_threshold and kw != keyword
            ]
            
            if high_similarity:
                match = KeywordMatch(
                    keyword=keyword,
                    similar_keywords=[kw for kw, _ in high_similarity],
                    similarity_score=max(score for _, score in high_similarity),
                    frequency=len(keyword_groups[keyword])
                )
                keyword_matches.append(match)
        
        return keyword_matches
    
    def create_keyword_summary(self, data: pd.DataFrame, title_column: str = 'Title') -> pd.DataFrame:
        """
        Create a summary of keywords with their frequency and performance metrics
        
        Args:
            data: DataFrame containing product data
            title_column: Name of the column containing titles
            
        Returns:
            pd.DataFrame: Summary of keywords with metrics
        """
        # Extract keywords from all titles
        all_keywords = []
        for title in data[title_column].dropna():
            keywords = self.extract_keywords_from_titles([title])
            all_keywords.extend(keywords)
        
        # Count keyword frequency
        keyword_counts = pd.Series(all_keywords).value_counts()
        
        # Create summary DataFrame
        summary_data = []
        for keyword, count in keyword_counts.items():
            # Find rows containing this keyword
            keyword_rows = data[data[title_column].str.contains(keyword, case=False, na=False)]
            
            if not keyword_rows.empty:
                summary_data.append({
                    'Keyword': keyword,
                    'Frequency': count,
                    'AvgSoldPrice': keyword_rows['AvgSoldPrice'].mean(),
                    'AvgShipping': keyword_rows['AvgShipping'].mean(),
                    'TotalSold': keyword_rows['TotalSold'].sum(),
                    'ItemSold': keyword_rows['ItemSold'].sum(),
                    'UniqueItems': len(keyword_rows)
                })
        
        return pd.DataFrame(summary_data)
    
    def identify_high_performance_keywords(self, summary: pd.DataFrame, 
                                         min_frequency: int = 5,
                                         min_avg_price: float = 10.0) -> pd.DataFrame:
        """
        Identify high-performance keywords based on frequency and price
        
        Args:
            summary: Keyword summary DataFrame
            min_frequency: Minimum frequency threshold
            min_avg_price: Minimum average price threshold
            
        Returns:
            pd.DataFrame: High-performance keywords
        """
        high_performance = summary[
            (summary['Frequency'] >= min_frequency) &
            (summary['AvgSoldPrice'] >= min_avg_price)
        ].copy()
        
        # Add performance score
        high_performance['PerformanceScore'] = (
            high_performance['Frequency'] * 
            high_performance['AvgSoldPrice'] * 
            high_performance['TotalSold']
        )
        
        # Sort by performance score
        high_performance = high_performance.sort_values('PerformanceScore', ascending=False)
        
        return high_performance
    
    def generate_product_research_keywords(self, data: pd.DataFrame, 
                                         title_column: str = 'Title') -> List[str]:
        """
        Generate keywords for product research based on duplicate analysis
        
        Args:
            data: DataFrame containing product data
            title_column: Name of the column containing titles
            
        Returns:
            List[str]: Keywords for product research
        """
        # Find duplicate keywords
        duplicate_matches = self.find_duplicate_keywords(data, title_column)
        
        # Extract unique keywords from duplicates
        research_keywords = set()
        for match in duplicate_matches:
            research_keywords.add(match.keyword)
            research_keywords.update(match.similar_keywords)
        
        # Add high-performance keywords
        summary = self.create_keyword_summary(data, title_column)
        high_performance = self.identify_high_performance_keywords(summary)
        
        # Add top performing keywords
        top_keywords = high_performance.head(20)['Keyword'].tolist()
        research_keywords.update(top_keywords)
        
        return list(research_keywords)
    
    def analyze_competition(self, data: pd.DataFrame, 
                          title_column: str = 'Title') -> Dict[str, Dict]:
        """
        Analyze competition for keywords
        
        Args:
            data: DataFrame containing product data
            title_column: Name of the column containing titles
            
        Returns:
            Dict[str, Dict]: Competition analysis by keyword
        """
        competition_analysis = {}
        
        # Get keyword summary
        summary = self.create_keyword_summary(data, title_column)
        
        for _, row in summary.iterrows():
            keyword = row['Keyword']
            
            # Find all items with this keyword
            keyword_items = data[data[title_column].str.contains(keyword, case=False, na=False)]
            
            # Analyze price distribution
            price_stats = keyword_items['AvgSoldPrice'].describe()
            
            # Analyze shipping distribution
            shipping_stats = keyword_items['AvgShipping'].describe()
            
            competition_analysis[keyword] = {
                'total_items': len(keyword_items),
                'avg_price': price_stats['mean'],
                'min_price': price_stats['min'],
                'max_price': price_stats['max'],
                'price_std': price_stats['std'],
                'avg_shipping': shipping_stats['mean'],
                'total_sold': keyword_items['TotalSold'].sum(),
                'avg_sold_per_item': keyword_items['TotalSold'].mean()
            }
        
        return competition_analysis
    
    def export_duplicate_report(self, data: pd.DataFrame, 
                               output_file: str = 'duplicate_keywords_report.csv') -> None:
        """
        Export duplicate keywords report to CSV
        
        Args:
            data: DataFrame containing product data
            output_file: Output file path
        """
        duplicate_matches = self.find_duplicate_keywords(data)
        
        report_data = []
        for match in duplicate_matches:
            report_data.append({
                'PrimaryKeyword': match.keyword,
                'SimilarKeywords': ', '.join(match.similar_keywords),
                'SimilarityScore': match.similarity_score,
                'Frequency': match.frequency
            })
        
        report_df = pd.DataFrame(report_data)
        report_df.to_csv(output_file, index=False)
        self.logger.info(f"Duplicate keywords report exported to {output_file}")
