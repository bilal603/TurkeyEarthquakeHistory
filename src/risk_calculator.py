"""
Risk Calculator Module for Earthquake Risk Analysis

This module calculates normalized risk scores based on earthquake parameters:
- Magnitude (primary factor)
- Depth (secondary factor) 
- Tsunami presence (high risk multiplier)

Risk levels: Low, Medium, High
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from typing import Tuple, Dict, List


class EarthquakeRiskCalculator:
    """Class to calculate earthquake risk scores based on multiple factors."""
    
    def __init__(self):
        """Initialize the risk calculator with default parameters."""
        self.magnitude_weight = 0.6  # Primary factor
        self.depth_weight = 0.3      # Secondary factor  
        self.tsunami_weight = 0.1    # Base tsunami contribution
        self.tsunami_multiplier = 1.5 # Additional tsunami risk multiplier
        
        # Risk thresholds (0-1 scale)
        self.low_threshold = 0.33
        self.medium_threshold = 0.66
        
        self.scaler_magnitude = MinMaxScaler()
        self.scaler_depth = MinMaxScaler()
        self.is_fitted = False
    
    def fit_scalers(self, data: pd.DataFrame) -> 'EarthquakeRiskCalculator':
        """
        Fit the scalers on the data to normalize magnitude and depth.
        
        Args:
            data (pd.DataFrame): Earthquake data with magnitude and depth columns
            
        Returns:
            EarthquakeRiskCalculator: Self for method chaining
        """
        # Fit magnitude scaler (higher magnitude = higher risk)
        magnitude_data = data['magnitude'].values.reshape(-1, 1)
        self.scaler_magnitude.fit(magnitude_data)
        
        # Fit depth scaler (shallower earthquakes are generally more dangerous)
        # We'll invert the depth so shallow = high risk
        depth_data = data['depth'].values.reshape(-1, 1)
        self.scaler_depth.fit(depth_data)
        
        self.is_fitted = True
        print("✓ Risk scalers fitted to data")
        return self
    
    def calculate_magnitude_score(self, magnitude: pd.Series) -> np.ndarray:
        """
        Calculate normalized magnitude risk score (0-1).
        Higher magnitude = higher risk.
        
        Args:
            magnitude (pd.Series): Earthquake magnitudes
            
        Returns:
            np.ndarray: Normalized magnitude scores
        """
        magnitude_data = magnitude.values.reshape(-1, 1) 
        magnitude_normalized = self.scaler_magnitude.transform(magnitude_data).flatten()
        
        # Apply exponential scaling to emphasize higher magnitudes
        magnitude_score = np.power(magnitude_normalized, 1.5)
        
        return magnitude_score
    
    def calculate_depth_score(self, depth: pd.Series) -> np.ndarray:
        """
        Calculate normalized depth risk score (0-1).
        Shallower earthquakes = higher risk.
        
        Args:
            depth (pd.Series): Earthquake depths in km
            
        Returns:
            np.ndarray: Normalized depth scores (inverted)
        """
        depth_data = depth.values.reshape(-1, 1)
        depth_normalized = self.scaler_depth.transform(depth_data).flatten()
        
        # Invert depth score (shallow = high risk)
        # Apply square root to moderate the effect
        depth_score = np.sqrt(1 - depth_normalized)
        
        return depth_score
    
    def calculate_tsunami_score(self, tsunami: pd.Series) -> np.ndarray:
        """
        Calculate tsunami risk contribution.
        
        Args:
            tsunami (pd.Series): Binary tsunami indicator (0/1)
            
        Returns:
            np.ndarray: Tsunami risk scores
        """
        return tsunami.values.astype(float)
    
    def calculate_base_risk_score(self, data: pd.DataFrame) -> np.ndarray:
        """
        Calculate base risk score using weighted combination of factors.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            np.ndarray: Base risk scores (0-1)
        """
        if not self.is_fitted:
            raise ValueError("Scalers not fitted. Call fit_scalers() first.")
        
        # Calculate individual component scores
        magnitude_score = self.calculate_magnitude_score(data['magnitude'])
        depth_score = self.calculate_depth_score(data['depth'])
        tsunami_score = self.calculate_tsunami_score(data['tsunami'])
        
        # Calculate weighted base score
        base_score = (
            self.magnitude_weight * magnitude_score +
            self.depth_weight * depth_score +
            self.tsunami_weight * tsunami_score
        )
        
        return base_score
    
    def apply_tsunami_multiplier(self, base_score: np.ndarray, tsunami: pd.Series) -> np.ndarray:
        """
        Apply tsunami multiplier to earthquakes with tsunami occurrence.
        
        Args:
            base_score (np.ndarray): Base risk scores
            tsunami (pd.Series): Binary tsunami indicator
            
        Returns:
            np.ndarray: Risk scores with tsunami multiplier applied
        """
        final_score = base_score.copy()
        tsunami_mask = tsunami.values == 1
        
        # Apply multiplier to tsunami events
        final_score[tsunami_mask] = final_score[tsunami_mask] * self.tsunami_multiplier
        
        # Ensure scores don't exceed 1.0
        final_score = np.clip(final_score, 0, 1)
        
        return final_score
    
    def calculate_risk_scores(self, data: pd.DataFrame) -> np.ndarray:
        """
        Calculate complete risk scores for earthquake data.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            np.ndarray: Final risk scores (0-1)
        """
        if not self.is_fitted:
            self.fit_scalers(data)
        
        # Calculate base risk score
        base_score = self.calculate_base_risk_score(data)
        
        # Apply tsunami multiplier
        final_score = self.apply_tsunami_multiplier(base_score, data['tsunami'])
        
        return final_score
    
    def categorize_risk(self, risk_scores: np.ndarray) -> np.ndarray:
        """
        Categorize risk scores into Low, Medium, High levels.
        
        Args:
            risk_scores (np.ndarray): Continuous risk scores (0-1)
            
        Returns:
            np.ndarray: Risk categories as strings
        """
        risk_categories = np.full(len(risk_scores), 'Low', dtype=object)
        risk_categories[risk_scores >= self.low_threshold] = 'Medium'
        risk_categories[risk_scores >= self.medium_threshold] = 'High'
        
        return risk_categories
    
    def add_risk_analysis(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Add risk scores and categories to earthquake data.
        
        Args:
            data (pd.DataFrame): Original earthquake data
            
        Returns:
            pd.DataFrame: Data with added risk columns
        """
        # Create a copy to avoid modifying original data
        result_data = data.copy()
        
        # Calculate risk scores
        risk_scores = self.calculate_risk_scores(data)
        risk_categories = self.categorize_risk(risk_scores)
        
        # Add new columns
        result_data['risk_score'] = risk_scores
        result_data['risk_level'] = risk_categories
        
        # Add component scores for analysis
        if self.is_fitted:
            result_data['magnitude_score'] = self.calculate_magnitude_score(data['magnitude'])
            result_data['depth_score'] = self.calculate_depth_score(data['depth'])
            result_data['tsunami_score'] = self.calculate_tsunami_score(data['tsunami'])
        
        return result_data
    
    def get_risk_summary(self, data: pd.DataFrame) -> Dict:
        """
        Get summary statistics of risk analysis.
        
        Args:
            data (pd.DataFrame): Data with risk analysis
            
        Returns:
            dict: Risk summary statistics
        """
        if 'risk_level' not in data.columns:
            raise ValueError("Risk analysis not performed. Call add_risk_analysis() first.")
        
        risk_counts = data['risk_level'].value_counts()
        total_records = len(data)
        
        summary = {
            'total_earthquakes': total_records,
            'risk_distribution': {
                'low': {
                    'count': int(risk_counts.get('Low', 0)),
                    'percentage': float(risk_counts.get('Low', 0) / total_records * 100)
                },
                'medium': {
                    'count': int(risk_counts.get('Medium', 0)),
                    'percentage': float(risk_counts.get('Medium', 0) / total_records * 100)
                },
                'high': {
                    'count': int(risk_counts.get('High', 0)),
                    'percentage': float(risk_counts.get('High', 0) / total_records * 100)
                }
            },
            'risk_score_stats': {
                'mean': float(data['risk_score'].mean()),
                'median': float(data['risk_score'].median()),
                'min': float(data['risk_score'].min()),
                'max': float(data['risk_score'].max()),
                'std': float(data['risk_score'].std())
            },
            'tsunami_risk_analysis': {
                'tsunami_events': int(data['tsunami'].sum()),
                'high_risk_with_tsunami': int(((data['risk_level'] == 'High') & (data['tsunami'] == 1)).sum()),
                'high_risk_without_tsunami': int(((data['risk_level'] == 'High') & (data['tsunami'] == 0)).sum())
            }
        }
        
        return summary
    
    def print_risk_summary(self, data: pd.DataFrame):
        """Print detailed risk analysis summary."""
        summary = self.get_risk_summary(data)
        
        print("\n" + "="*50)
        print("⚠️  EARTHQUAKE RISK ANALYSIS SUMMARY")
        print("="*50)
        
        print(f"📊 Total Earthquakes Analyzed: {summary['total_earthquakes']:,}")
        
        print(f"\n🎯 Risk Level Distribution:")
        for level, stats in summary['risk_distribution'].items():
            print(f"   {level.upper():>6}: {stats['count']:>6,} ({stats['percentage']:>5.1f}%)")
        
        print(f"\n📈 Risk Score Statistics:")
        stats = summary['risk_score_stats']
        print(f"   Mean:   {stats['mean']:.3f}")
        print(f"   Median: {stats['median']:.3f}")
        print(f"   Range:  {stats['min']:.3f} - {stats['max']:.3f}")
        print(f"   Std:    {stats['std']:.3f}")
        
        print(f"\n🌊 Tsunami Risk Analysis:")
        tsunami_stats = summary['tsunami_risk_analysis']
        print(f"   Total Tsunami Events: {tsunami_stats['tsunami_events']:,}")
        print(f"   High Risk with Tsunami: {tsunami_stats['high_risk_with_tsunami']:,}")
        print(f"   High Risk without Tsunami: {tsunami_stats['high_risk_without_tsunami']:,}")
        
        if tsunami_stats['tsunami_events'] > 0:
            tsunami_high_risk_rate = tsunami_stats['high_risk_with_tsunami'] / tsunami_stats['tsunami_events'] * 100
            print(f"   Tsunami → High Risk Rate: {tsunami_high_risk_rate:.1f}%")


def calculate_earthquake_risk(data: pd.DataFrame, 
                            magnitude_weight: float = 0.6,
                            depth_weight: float = 0.3,
                            tsunami_weight: float = 0.1) -> pd.DataFrame:
    """
    Convenience function to calculate earthquake risk for a dataset.
    
    Args:
        data (pd.DataFrame): Earthquake data
        magnitude_weight (float): Weight for magnitude component
        depth_weight (float): Weight for depth component  
        tsunami_weight (float): Weight for tsunami component
        
    Returns:
        pd.DataFrame: Data with risk analysis added
    """
    calculator = EarthquakeRiskCalculator()
    calculator.magnitude_weight = magnitude_weight
    calculator.depth_weight = depth_weight
    calculator.tsunami_weight = tsunami_weight
    
    result = calculator.add_risk_analysis(data)
    calculator.print_risk_summary(result)
    
    return result


if __name__ == "__main__":
    # Test the risk calculator with sample data
    print("🧪 Testing Risk Calculator...")
    
    # Create sample data
    sample_data = pd.DataFrame({
        'magnitude': [5.5, 7.2, 4.1, 8.9, 6.3, 3.8, 7.8],
        'depth': [10, 50, 150, 5, 80, 200, 25],
        'tsunami': [0, 1, 0, 1, 0, 0, 1],
        'latitude': [35.0, 36.0, 37.0, 38.0, 39.0, 40.0, 41.0],
        'longitude': [25.0, 26.0, 27.0, 28.0, 29.0, 30.0, 31.0]
    })
    
    try:
        result = calculate_earthquake_risk(sample_data)
        print(f"\n✅ Risk calculation completed for {len(result)} sample records")
        print("\nSample Results:")
        print(result[['magnitude', 'depth', 'tsunami', 'risk_score', 'risk_level']].round(3))
    except Exception as e:
        print(f"❌ Error: {e}")