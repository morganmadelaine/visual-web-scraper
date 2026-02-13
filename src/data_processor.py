"""
Data Processing and Cleaning Module
"""

import re
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Optional
from loguru import logger
import json


class DataProcessor:
    """
    Handles data cleaning, parsing, and export:
    - Text parsing (prices, numbers, dates)
    - Data validation
    - Format conversion
    - Export to CSV/JSON
    """
    
    def __init__(self, config: Dict):
        """
        Initialize Data Processor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.data_config = config.get("data", {})
        self.decimal_sep = self.data_config.get("number_parsing", {}).get("decimal_separator", ",")
        self.thousands_sep = self.data_config.get("number_parsing", {}).get("thousands_separator", " ")
        
        logger.info("DataProcessor initialized")
    
    def parse_price(
        self, 
        text: str,
        currency: str = "EUR"
    ) -> Optional[Dict[str, Any]]:
        """
        Extract and parse price from text
        
        Args:
            text: Input text containing price
            currency: Expected currency (EUR, USD, GBP)
            
        Returns:
            Dictionary with parsed price data or None
        """
        try:
            # Remove whitespace
            text = text.strip()
            
            # Pattern for European format: 1 234 567,89 €
            pattern_eur = r'([\d\s]+)[,.](\d{1,2})\s*€'
            # Pattern for US format: $1,234,567.89
            pattern_usd = r'\$\s*([\d,]+)[.](\d{1,2})'
            # Pattern for numbers only
            pattern_num = r'([\d\s' + self.thousands_sep + r']+)[' + self.decimal_sep + r'](\d{1,2})'
            
            match = None
            detected_currency = currency
            
            if '€' in text:
                match = re.search(pattern_eur, text)
                detected_currency = "EUR"
            elif '$' in text:
                match = re.search(pattern_usd, text)
                detected_currency = "USD"
            else:
                match = re.search(pattern_num, text)
            
            if match:
                # Extract integer and decimal parts
                integer_part = match.group(1).replace(' ', '').replace(',', '').replace(self.thousands_sep, '')
                decimal_part = match.group(2) if len(match.groups()) > 1 else "00"
                
                # Construct float value
                price_value = float(f"{integer_part}.{decimal_part}")
                
                result = {
                    "value": price_value,
                    "currency": detected_currency,
                    "original_text": text,
                    "formatted": f"{price_value:,.2f} {detected_currency}"
                }
                
                logger.debug(f"Parsed price: {result['formatted']} from '{text}'")
                return result
            
            logger.warning(f"Could not parse price from: {text}")
            return None
            
        except Exception as e:
            logger.error(f"Price parsing failed: {e}")
            return None
    
    def parse_number(self, text: str) -> Optional[float]:
        """
        Extract and parse numeric value from text
        
        Args:
            text: Input text containing number
            
        Returns:
            Parsed float value or None
        """
        try:
            # Remove all non-numeric characters except separators
            cleaned = re.sub(r'[^\d' + self.decimal_sep + self.thousands_sep + r'-]', '', text)
            
            # Replace separators
            cleaned = cleaned.replace(self.thousands_sep, '')
            cleaned = cleaned.replace(self.decimal_sep, '.')
            
            # Convert to float
            value = float(cleaned)
            logger.debug(f"Parsed number: {value} from '{text}'")
            return value
            
        except Exception as e:
            logger.warning(f"Number parsing failed for '{text}': {e}")
            return None
    
    def parse_percentage(self, text: str) -> Optional[float]:
        """
        Extract percentage from text
        
        Args:
            text: Input text (e.g., "+2.5%", "-1.23%")
            
        Returns:
            Percentage as float or None
        """
        try:
            # Pattern for percentage with optional sign
            pattern = r'([+-]?\d+[.,]\d+)%'
            match = re.search(pattern, text)
            
            if match:
                value_str = match.group(1).replace(',', '.')
                value = float(value_str)
                logger.debug(f"Parsed percentage: {value}% from '{text}'")
                return value
            
            logger.warning(f"Could not parse percentage from: {text}")
            return None
            
        except Exception as e:
            logger.error(f"Percentage parsing failed: {e}")
            return None
    
    def parse_date(
        self, 
        text: str,
        formats: Optional[List[str]] = None
    ) -> Optional[datetime]:
        """
        Parse date from text
        
        Args:
            text: Date text
            formats: List of datetime formats to try
            
        Returns:
            Parsed datetime object or None
        """
        if formats is None:
            formats = [
                "%Y-%m-%d",
                "%d/%m/%Y",
                "%m/%d/%Y",
                "%d-%m-%Y",
                "%Y/%m/%d",
                "%d %B %Y",
                "%B %d, %Y"
            ]
        
        for fmt in formats:
            try:
                date_obj = datetime.strptime(text.strip(), fmt)
                logger.debug(f"Parsed date: {date_obj} from '{text}'")
                return date_obj
            except ValueError:
                continue
        
        logger.warning(f"Could not parse date from: {text}")
        return None
    
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text
        
        Args:
            text: Input text
            
        Returns:
            Cleaned text
        """
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters (keep alphanumeric, spaces, and common punctuation)
        text = re.sub(r'[^\w\s,.\-€$£%]', '', text)
        
        # Strip and return
        return text.strip()
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Validate scraped data
        
        Args:
            data: Data dictionary
            
        Returns:
            True if valid, False otherwise
        """
        # Check required fields
        if not data:
            logger.warning("Empty data received")
            return False
        
        # Check if all values are None
        if all(v is None for v in data.values()):
            logger.warning("All data values are None")
            return False
        
        logger.debug("Data validation passed")
        return True
    
    def create_dataframe(
        self, 
        data_list: List[Dict[str, Any]]
    ) -> pd.DataFrame:
        """
        Convert list of dictionaries to pandas DataFrame
        
        Args:
            data_list: List of data dictionaries
            
        Returns:
            Pandas DataFrame
        """
        try:
            df = pd.DataFrame(data_list)
            
            # Add timestamp
            df['scraped_at'] = datetime.now()
            
            logger.info(f"Created DataFrame with {len(df)} rows")
            return df
            
        except Exception as e:
            logger.error(f"DataFrame creation failed: {e}")
            return pd.DataFrame()
    
    def export_to_csv(
        self, 
        df: pd.DataFrame, 
        filepath: str,
        index: bool = False
    ) -> bool:
        """
        Export DataFrame to CSV
        
        Args:
            df: Pandas DataFrame
            filepath: Output file path
            index: Include index in CSV
            
        Returns:
            True if successful, False otherwise
        """
        try:
            df.to_csv(filepath, index=index, encoding='utf-8-sig')
            logger.info(f"Data exported to CSV: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            return False
    
    def export_to_json(
        self, 
        df: pd.DataFrame, 
        filepath: str,
        orient: str = 'records'
    ) -> bool:
        """
        Export DataFrame to JSON
        
        Args:
            df: Pandas DataFrame
            filepath: Output file path
            orient: JSON orientation ('records', 'index', 'columns')
            
        Returns:
            True if successful, False otherwise
        """
        try:
            df.to_json(
                filepath, 
                orient=orient, 
                date_format='iso',
                indent=2
            )
            logger.info(f"Data exported to JSON: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"JSON export failed: {e}")
            return False
    
    def export_data(
        self, 
        df: pd.DataFrame, 
        filepath: str
    ) -> bool:
        """
        Export data based on configured format
        
        Args:
            df: Pandas DataFrame
            filepath: Output file path (without extension)
            
        Returns:
            True if successful, False otherwise
        """
        output_format = self.data_config.get("output_format", "csv")
        
        if output_format == "csv":
            return self.export_to_csv(df, f"{filepath}.csv")
        elif output_format == "json":
            return self.export_to_json(df, f"{filepath}.json")
        elif output_format == "parquet":
            try:
                df.to_parquet(f"{filepath}.parquet")
                logger.info(f"Data exported to Parquet: {filepath}.parquet")
                return True
            except Exception as e:
                logger.error(f"Parquet export failed: {e}")
                return False
        else:
            logger.error(f"Unsupported output format: {output_format}")
            return False
    
    def aggregate_data(
        self, 
        df: pd.DataFrame,
        group_by: str,
        aggregations: Dict[str, str]
    ) -> pd.DataFrame:
        """
        Aggregate data by specified column
        
        Args:
            df: Pandas DataFrame
            group_by: Column to group by
            aggregations: Dict of column -> aggregation function
            
        Returns:
            Aggregated DataFrame
        """
        try:
            result = df.groupby(group_by).agg(aggregations).reset_index()
            logger.info(f"Data aggregated by {group_by}")
            return result
            
        except Exception as e:
            logger.error(f"Data aggregation failed: {e}")
            return df
