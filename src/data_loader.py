"""
Data Loader Module for Earthquake Risk Analysis

This module handles loading and preprocessing of earthquake data from CSV files.
Includes data validation, cleaning, and basic statistical information.
"""

import pandas as pd
import numpy as np
import os
from typing import Tuple, Optional


class EarthquakeDataLoader:
    """Class to handle earthquake data loading and preprocessing."""
    
    def __init__(self, data_path: str = "data/earthquake_data_tsunami.csv"):
        """
        Initialize the data loader.
        
        Args:
            data_path (str): Path to the earthquake CSV file
        """
        self.data_path = data_path
        self.data = None
        self.raw_data = None
    
    def load_data(self) -> pd.DataFrame:
        """
        Load earthquake data from CSV file.
        
        Returns:
            pd.DataFrame: Loaded earthquake data
            
        Raises:
            FileNotFoundError: If the CSV file doesn't exist
            pd.errors.EmptyDataError: If the CSV file is empty
        """
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Data file not found: {self.data_path}")
        
        try:
            self.raw_data = pd.read_csv(self.data_path)
            print(f"✓ Successfully loaded {len(self.raw_data)} records from {self.data_path}")
            
            # Store a copy for preprocessing
            self.data = self.raw_data.copy()
            
            return self.data
            
        except pd.errors.EmptyDataError:
            raise pd.errors.EmptyDataError(f"The file {self.data_path} is empty")
        except Exception as e:
            raise Exception(f"Error loading data: {str(e)}")
    
    def validate_columns(self) -> bool:
        """
        Validate that required columns exist in the dataset.
        
        Returns:
            bool: True if all required columns exist
        """
        required_columns = [
            'magnitude', 'depth', 'latitude', 'longitude', 
            'cdi', 'mmi', 'sig', 'nst', 'gap', 'dmin', 
            'Year', 'Month', 'tsunami'
        ]
        
        missing_columns = [col for col in required_columns if col not in self.data.columns]
        
        if missing_columns:
            print(f"⚠️ Missing required columns: {missing_columns}")
            print(f"Available columns: {list(self.data.columns)}")
            return False
        
        print("✓ All required columns are present")
        return True
    
    def clean_data(self) -> pd.DataFrame:
        """
        Clean and preprocess the earthquake data.
        
        Returns:
            pd.DataFrame: Cleaned earthquake data
        """
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        print("🧹 Cleaning data...")
        
        # Store original count
        original_count = len(self.data)
        
        # Remove rows with missing critical values
        critical_columns = ['magnitude', 'depth', 'latitude', 'longitude', 'Year']
        self.data = self.data.dropna(subset=critical_columns)
        
        # Handle missing values in other columns
        numeric_columns = ['cdi', 'mmi', 'sig', 'nst', 'gap', 'dmin']
        for col in numeric_columns:
            if col in self.data.columns:
                self.data[col] = pd.to_numeric(self.data[col], errors='coerce')
                self.data[col] = self.data[col].fillna(self.data[col].median())
        
        # Ensure tsunami column is binary (0/1)
        if 'tsunami' in self.data.columns:
            self.data['tsunami'] = pd.to_numeric(self.data['tsunami'], errors='coerce').fillna(0)
            self.data['tsunami'] = self.data['tsunami'].astype(int)
        
        # Validate latitude and longitude ranges
        self.data = self.data[
            (self.data['latitude'] >= -90) & (self.data['latitude'] <= 90) &
            (self.data['longitude'] >= -180) & (self.data['longitude'] <= 180)
        ]
        
        # Validate magnitude (reasonable range)
        self.data = self.data[
            (self.data['magnitude'] >= 0) & (self.data['magnitude'] <= 10)
        ]
        
        # Validate depth (positive values)
        self.data = self.data[self.data['depth'] >= 0]
        
        # Create datetime column if not exists
        if 'Date' not in self.data.columns:
            # Assume day 1 if only year and month available
            self.data['Month'] = self.data['Month'].fillna(1)
            self.data['Date'] = pd.to_datetime(
                self.data[['Year', 'Month']].assign(Day=1), 
                errors='coerce'
            )
        
        cleaned_count = len(self.data)
        removed_count = original_count - cleaned_count
        
        print(f"✓ Data cleaning completed:")
        print(f"  - Original records: {original_count}")
        print(f"  - Cleaned records: {cleaned_count}")
        print(f"  - Removed records: {removed_count}")
        
        return self.data
    
    def get_data_summary(self) -> dict:
        """
        Get summary statistics of the loaded data.
        
        Returns:
            dict: Summary statistics
        """
        if self.data is None:
            raise ValueError("Data not loaded. Call load_data() first.")
        
        summary = {
            'total_records': len(self.data),
            'date_range': {
                'start_year': int(self.data['Year'].min()),
                'end_year': int(self.data['Year'].max())
            },
            'magnitude_stats': {
                'min': float(self.data['magnitude'].min()),
                'max': float(self.data['magnitude'].max()),
                'mean': float(self.data['magnitude'].mean()),
                'median': float(self.data['magnitude'].median())
            },
            'depth_stats': {
                'min': float(self.data['depth'].min()),
                'max': float(self.data['depth'].max()),
                'mean': float(self.data['depth'].mean()),
                'median': float(self.data['depth'].median())
            },
            'tsunami_count': int(self.data['tsunami'].sum()) if 'tsunami' in self.data.columns else 0,
            'geographic_bounds': {
                'lat_min': float(self.data['latitude'].min()),
                'lat_max': float(self.data['latitude'].max()),
                'lon_min': float(self.data['longitude'].min()),
                'lon_max': float(self.data['longitude'].max())
            }
        }
        
        return summary
    
    def print_data_info(self):
        """Print detailed information about the loaded data."""
        if self.data is None:
            print("❌ No data loaded")
            return
        
        print("\n" + "="*50)
        print("📊 EARTHQUAKE DATA SUMMARY")
        print("="*50)
        
        summary = self.get_data_summary()
        
        print(f"📈 Total Records: {summary['total_records']:,}")
        print(f"📅 Date Range: {summary['date_range']['start_year']} - {summary['date_range']['end_year']}")
        print(f"🌊 Tsunami Events: {summary['tsunami_count']:,}")
        
        print(f"\n🔢 Magnitude Statistics:")
        print(f"   Min: {summary['magnitude_stats']['min']:.2f}")
        print(f"   Max: {summary['magnitude_stats']['max']:.2f}")
        print(f"   Mean: {summary['magnitude_stats']['mean']:.2f}")
        print(f"   Median: {summary['magnitude_stats']['median']:.2f}")
        
        print(f"\n⬇️ Depth Statistics (km):")
        print(f"   Min: {summary['depth_stats']['min']:.2f}")
        print(f"   Max: {summary['depth_stats']['max']:.2f}")
        print(f"   Mean: {summary['depth_stats']['mean']:.2f}")
        print(f"   Median: {summary['depth_stats']['median']:.2f}")
        
        print(f"\n🗺️ Geographic Coverage:")
        print(f"   Latitude: {summary['geographic_bounds']['lat_min']:.2f} to {summary['geographic_bounds']['lat_max']:.2f}")
        print(f"   Longitude: {summary['geographic_bounds']['lon_min']:.2f} to {summary['geographic_bounds']['lon_max']:.2f}")
        
        print("\n📋 Column Information:")
        print(self.data.info())


def load_earthquake_data(file_path: str = "data/earthquake_data_tsunami.csv") -> Tuple[pd.DataFrame, dict]:
    """
    Convenience function to load and clean earthquake data.
    
    Args:
        file_path (str): Path to the earthquake CSV file
        
    Returns:
        tuple: (cleaned_dataframe, summary_statistics)
    """
    loader = EarthquakeDataLoader(file_path)
    
    # Load data
    data = loader.load_data()
    
    # Validate columns
    if not loader.validate_columns():
        raise ValueError("Dataset is missing required columns")
    
    # Clean data
    cleaned_data = loader.clean_data()
    
    # Get summary
    summary = loader.get_data_summary()
    
    # Print info
    loader.print_data_info()
    
    return cleaned_data, summary


if __name__ == "__main__":
    # Test the data loader
    try:
        data, summary = load_earthquake_data()
        print(f"\n✅ Successfully loaded {len(data)} earthquake records")
        print(f"🗓️ Data spans from {summary['date_range']['start_year']} to {summary['date_range']['end_year']}")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n💡 Make sure 'earthquake_data_tsunami.csv' is in the 'data/' directory")