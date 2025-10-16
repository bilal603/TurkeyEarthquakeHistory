"""
Trends Analysis Module for Earthquake Risk Analysis

This module performs temporal and statistical trend analysis including:
- Yearly earthquake frequency and magnitude trends
- Tsunami occurrence patterns over time
- Seasonal analysis (monthly patterns)
- Risk level trends
- Statistical significance testing
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import warnings
from typing import Dict, List, Tuple, Optional
import os

warnings.filterwarnings('ignore')


class EarthquakeTrendsAnalyzer:
    """Class to analyze temporal trends in earthquake data."""
    
    def __init__(self, output_dir: str = "outputs"):
        """
        Initialize the trends analyzer.
        
        Args:
            output_dir (str): Directory to save analysis outputs
        """
        self.output_dir = output_dir
        self.data = None
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Set plotting style
        plt.style.use('default')
        sns.set_palette("husl")
        
        # Color schemes
        self.risk_colors = {
            'Low': '#2E8B57',
            'Medium': '#FF8C00', 
            'High': '#DC143C'
        }
    
    def prepare_temporal_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare data for temporal analysis.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            pd.DataFrame: Data prepared for temporal analysis
        """
        # Create a copy to avoid modifying original
        temporal_data = data.copy()
        
        # Ensure we have required columns
        if 'Date' not in temporal_data.columns:
            # Create date from Year and Month columns
            temporal_data['Month'] = temporal_data['Month'].fillna(1)
            temporal_data['Date'] = pd.to_datetime(
                temporal_data[['Year', 'Month']].assign(Day=1),
                errors='coerce'
            )
        
        # Convert Date to datetime if it's not already
        if not pd.api.types.is_datetime64_any_dtype(temporal_data['Date']):
            temporal_data['Date'] = pd.to_datetime(temporal_data['Date'], errors='coerce')
        
        # Remove rows with invalid dates
        temporal_data = temporal_data.dropna(subset=['Date'])
        
        # Extract additional time components
        temporal_data['Year'] = temporal_data['Date'].dt.year
        temporal_data['Month'] = temporal_data['Date'].dt.month
        temporal_data['Quarter'] = temporal_data['Date'].dt.quarter
        temporal_data['Decade'] = (temporal_data['Year'] // 10) * 10
        
        # Sort by date
        temporal_data = temporal_data.sort_values('Date')
        
        self.data = temporal_data
        return temporal_data
    
    def analyze_yearly_trends(self) -> Dict:
        """
        Analyze yearly trends in earthquake frequency and characteristics.
        
        Returns:
            dict: Yearly trend analysis results
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        # Group by year
        yearly_stats = self.data.groupby('Year').agg({
            'magnitude': ['count', 'mean', 'max', 'std'],
            'depth': 'mean',
            'tsunami': 'sum',
            'risk_score': 'mean'
        }).round(3)
        
        # Flatten column names
        yearly_stats.columns = ['_'.join(col).strip() for col in yearly_stats.columns]
        yearly_stats = yearly_stats.reset_index()
        
        # Rename columns for clarity
        column_mapping = {
            'magnitude_count': 'earthquake_count',
            'magnitude_mean': 'avg_magnitude',
            'magnitude_max': 'max_magnitude', 
            'magnitude_std': 'magnitude_std',
            'depth_mean': 'avg_depth',
            'tsunami_sum': 'tsunami_count',
            'risk_score_mean': 'avg_risk_score'
        }
        yearly_stats = yearly_stats.rename(columns=column_mapping)
        
        # Calculate trend statistics using linear regression
        years = yearly_stats['Year'].values.reshape(-1, 1)
        
        trends = {}
        for column in ['earthquake_count', 'avg_magnitude', 'tsunami_count', 'avg_risk_score']:
            if column in yearly_stats.columns:
                y = yearly_stats[column].values
                reg = LinearRegression().fit(years, y)
                slope = reg.coef_[0]
                r_squared = reg.score(years, y)
                
                # Statistical significance test
                n = len(y)
                if n > 2:
                    correlation, p_value = stats.pearsonr(yearly_stats['Year'], y)
                else:
                    correlation, p_value = 0, 1
                
                trends[column] = {
                    'slope': slope,
                    'r_squared': r_squared,
                    'correlation': correlation,
                    'p_value': p_value,
                    'trend_direction': 'increasing' if slope > 0 else 'decreasing',
                    'significant': p_value < 0.05
                }
        
        return {
            'yearly_data': yearly_stats,
            'trend_analysis': trends,
            'total_years': len(yearly_stats),
            'year_range': f"{yearly_stats['Year'].min()}-{yearly_stats['Year'].max()}"
        }
    
    def analyze_monthly_patterns(self) -> Dict:
        """
        Analyze seasonal/monthly patterns in earthquake occurrence.
        
        Returns:
            dict: Monthly pattern analysis results
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        # Group by month
        monthly_stats = self.data.groupby('Month').agg({
            'magnitude': ['count', 'mean'],
            'tsunami': 'sum',
            'risk_score': 'mean'
        }).round(3)
        
        # Flatten column names
        monthly_stats.columns = ['_'.join(col).strip() for col in monthly_stats.columns]
        monthly_stats = monthly_stats.reset_index()
        
        # Rename columns
        monthly_stats = monthly_stats.rename(columns={
            'magnitude_count': 'earthquake_count',
            'magnitude_mean': 'avg_magnitude',
            'tsunami_sum': 'tsunami_count',
            'risk_score_mean': 'avg_risk_score'
        })
        
        # Add month names
        month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        monthly_stats['month_name'] = [month_names[i-1] for i in monthly_stats['Month']]
        
        # Statistical tests for seasonality
        earthquake_counts = monthly_stats['earthquake_count'].values
        
        # Chi-square test for uniform distribution
        expected_freq = np.mean(earthquake_counts)
        chi2_stat, chi2_p_value = stats.chisquare(earthquake_counts)
        
        # Calculate seasonal indices
        seasonal_index = earthquake_counts / np.mean(earthquake_counts) * 100
        monthly_stats['seasonal_index'] = seasonal_index.round(1)
        
        return {
            'monthly_data': monthly_stats,
            'seasonality_test': {
                'chi2_statistic': chi2_stat,
                'chi2_p_value': chi2_p_value,
                'is_seasonal': chi2_p_value < 0.05
            },
            'peak_month': month_names[np.argmax(earthquake_counts)],
            'lowest_month': month_names[np.argmin(earthquake_counts)]
        }
    
    def analyze_tsunami_trends(self) -> Dict:
        """
        Analyze trends in tsunami-related earthquakes.
        
        Returns:
            dict: Tsunami trend analysis results
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        # Filter tsunami events
        tsunami_data = self.data[self.data['tsunami'] == 1].copy()
        
        if len(tsunami_data) == 0:
            return {
                'total_tsunami_events': 0,
                'message': 'No tsunami events found in the dataset'
            }
        
        # Yearly tsunami analysis
        yearly_tsunami = tsunami_data.groupby('Year').agg({
            'magnitude': ['count', 'mean', 'max'],
            'depth': 'mean',
            'risk_score': 'mean'
        }).round(3)
        
        yearly_tsunami.columns = ['_'.join(col).strip() for col in yearly_tsunami.columns]
        yearly_tsunami = yearly_tsunami.reset_index()
        yearly_tsunami = yearly_tsunami.rename(columns={
            'magnitude_count': 'tsunami_count',
            'magnitude_mean': 'avg_magnitude',
            'magnitude_max': 'max_magnitude',
            'depth_mean': 'avg_depth',
            'risk_score_mean': 'avg_risk_score'
        })
        
        # Tsunami frequency trend
        if len(yearly_tsunami) > 2:
            years = yearly_tsunami['Year'].values.reshape(-1, 1)
            tsunami_counts = yearly_tsunami['tsunami_count'].values
            reg = LinearRegression().fit(years, tsunami_counts)
            trend_slope = reg.coef_[0]
            trend_r2 = reg.score(years, tsunami_counts)
            correlation, p_value = stats.pearsonr(yearly_tsunami['Year'], tsunami_counts)
        else:
            trend_slope = 0
            trend_r2 = 0
            correlation = 0
            p_value = 1
        
        # Tsunami magnitude characteristics
        tsunami_mag_stats = {
            'mean_magnitude': float(tsunami_data['magnitude'].mean()),
            'median_magnitude': float(tsunami_data['magnitude'].median()),
            'min_magnitude': float(tsunami_data['magnitude'].min()),
            'max_magnitude': float(tsunami_data['magnitude'].max()),
            'std_magnitude': float(tsunami_data['magnitude'].std())
        }
        
        # Compare tsunami vs non-tsunami events
        non_tsunami_data = self.data[self.data['tsunami'] == 0]
        
        comparison = {}
        if len(non_tsunami_data) > 0:
            # T-test for magnitude difference
            tsunami_mags = tsunami_data['magnitude'].values
            non_tsunami_mags = non_tsunami_data['magnitude'].values
            t_stat, t_p_value = stats.ttest_ind(tsunami_mags, non_tsunami_mags)
            
            comparison = {
                'tsunami_avg_magnitude': float(np.mean(tsunami_mags)),
                'non_tsunami_avg_magnitude': float(np.mean(non_tsunami_mags)),
                'magnitude_difference': float(np.mean(tsunami_mags) - np.mean(non_tsunami_mags)),
                't_statistic': t_stat,
                't_p_value': t_p_value,
                'significantly_different': t_p_value < 0.05
            }
        
        return {
            'total_tsunami_events': len(tsunami_data),
            'tsunami_percentage': len(tsunami_data) / len(self.data) * 100,
            'yearly_tsunami_data': yearly_tsunami,
            'trend_analysis': {
                'slope': trend_slope,
                'r_squared': trend_r2,
                'correlation': correlation,
                'p_value': p_value,
                'trend_direction': 'increasing' if trend_slope > 0 else 'decreasing',
                'significant': p_value < 0.05
            },
            'magnitude_statistics': tsunami_mag_stats,
            'tsunami_vs_non_tsunami': comparison
        }
    
    def analyze_risk_level_trends(self) -> Dict:
        """
        Analyze trends in risk level distribution over time.
        
        Returns:
            dict: Risk level trend analysis
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        # Yearly risk level distribution
        risk_yearly = pd.crosstab(self.data['Year'], self.data['risk_level'], normalize='index') * 100
        risk_yearly = risk_yearly.round(1)
        
        # Overall trend in high-risk earthquakes
        high_risk_trend = risk_yearly['High'] if 'High' in risk_yearly.columns else pd.Series()
        
        if len(high_risk_trend) > 2:
            years = np.array(high_risk_trend.index).reshape(-1, 1)
            values = high_risk_trend.values
            reg = LinearRegression().fit(years, values)
            trend_slope = reg.coef_[0]
            trend_r2 = reg.score(years, values)
            correlation, p_value = stats.pearsonr(high_risk_trend.index, values)
        else:
            trend_slope = 0
            trend_r2 = 0
            correlation = 0
            p_value = 1
        
        return {
            'yearly_risk_distribution': risk_yearly,
            'high_risk_trend': {
                'slope': trend_slope,
                'r_squared': trend_r2,
                'correlation': correlation,
                'p_value': p_value,
                'trend_direction': 'increasing' if trend_slope > 0 else 'decreasing',
                'significant': p_value < 0.05
            }
        }
    
    def create_trend_visualizations(self) -> plt.Figure:
        """
        Create comprehensive trend visualization plots.
        
        Returns:
            plt.Figure: Combined trend plots
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        # Get analysis results
        yearly_results = self.analyze_yearly_trends()
        monthly_results = self.analyze_monthly_patterns()
        tsunami_results = self.analyze_tsunami_trends()
        
        # Create figure with subplots
        fig, axes = plt.subplots(3, 2, figsize=(16, 18))
        fig.suptitle('Earthquake Temporal Trends Analysis', fontsize=16, fontweight='bold')
        
        yearly_data = yearly_results['yearly_data']
        monthly_data = monthly_results['monthly_data']
        
        # 1. Yearly earthquake count trend
        axes[0, 0].plot(yearly_data['Year'], yearly_data['earthquake_count'], 
                       marker='o', linewidth=2, markersize=4)
        axes[0, 0].set_title('Annual Earthquake Frequency')
        axes[0, 0].set_xlabel('Year')
        axes[0, 0].set_ylabel('Number of Earthquakes')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Add trend line
        z = np.polyfit(yearly_data['Year'], yearly_data['earthquake_count'], 1)
        p = np.poly1d(z)
        axes[0, 0].plot(yearly_data['Year'], p(yearly_data['Year']), 
                       "--", alpha=0.8, color='red', linewidth=2)
        
        # 2. Yearly average magnitude trend
        axes[0, 1].plot(yearly_data['Year'], yearly_data['avg_magnitude'], 
                       marker='s', linewidth=2, markersize=4, color='orange')
        axes[0, 1].set_title('Annual Average Magnitude')
        axes[0, 1].set_xlabel('Year')
        axes[0, 1].set_ylabel('Average Magnitude')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Add trend line
        z = np.polyfit(yearly_data['Year'], yearly_data['avg_magnitude'], 1)
        p = np.poly1d(z)
        axes[0, 1].plot(yearly_data['Year'], p(yearly_data['Year']), 
                       "--", alpha=0.8, color='red', linewidth=2)
        
        # 3. Monthly earthquake distribution
        axes[1, 0].bar(monthly_data['month_name'], monthly_data['earthquake_count'], 
                      color='lightblue', edgecolor='navy', alpha=0.7)
        axes[1, 0].set_title('Monthly Earthquake Distribution')
        axes[1, 0].set_xlabel('Month')
        axes[1, 0].set_ylabel('Total Earthquakes')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # 4. Seasonal index
        axes[1, 1].bar(monthly_data['month_name'], monthly_data['seasonal_index'], 
                      color='lightgreen', edgecolor='darkgreen', alpha=0.7)
        axes[1, 1].axhline(y=100, color='red', linestyle='--', alpha=0.8, label='Average (100)')
        axes[1, 1].set_title('Seasonal Index by Month')
        axes[1, 1].set_xlabel('Month')
        axes[1, 1].set_ylabel('Seasonal Index')
        axes[1, 1].tick_params(axis='x', rotation=45)
        axes[1, 1].legend()
        
        # 5. Tsunami events over time
        if tsunami_results['total_tsunami_events'] > 0:
            tsunami_yearly = tsunami_results['yearly_tsunami_data']
            axes[2, 0].bar(tsunami_yearly['Year'], tsunami_yearly['tsunami_count'], 
                          color='red', alpha=0.6, edgecolor='darkred')
            axes[2, 0].set_title('Annual Tsunami Events')
            axes[2, 0].set_xlabel('Year')
            axes[2, 0].set_ylabel('Number of Tsunami Events')
        else:
            axes[2, 0].text(0.5, 0.5, 'No Tsunami Events\nFound in Dataset', 
                           ha='center', va='center', transform=axes[2, 0].transAxes,
                           fontsize=12, bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
            axes[2, 0].set_title('Annual Tsunami Events')
        
        # 6. Risk level distribution over time (if sufficient data)
        if len(yearly_data) > 2:
            risk_data = self.data.groupby(['Year', 'risk_level']).size().unstack(fill_value=0)
            risk_percentages = risk_data.div(risk_data.sum(axis=1), axis=0) * 100
            
            bottom = np.zeros(len(risk_percentages))
            for risk_level in ['Low', 'Medium', 'High']:
                if risk_level in risk_percentages.columns:
                    axes[2, 1].bar(risk_percentages.index, risk_percentages[risk_level], 
                                  bottom=bottom, label=risk_level, 
                                  color=self.risk_colors[risk_level], alpha=0.8)
                    bottom += risk_percentages[risk_level]
            
            axes[2, 1].set_title('Risk Level Distribution Over Time')
            axes[2, 1].set_xlabel('Year')
            axes[2, 1].set_ylabel('Percentage')
            axes[2, 1].legend()
        else:
            axes[2, 1].text(0.5, 0.5, 'Insufficient Data\nfor Risk Trend Analysis', 
                           ha='center', va='center', transform=axes[2, 1].transAxes,
                           fontsize=12, bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgray"))
            axes[2, 1].set_title('Risk Level Distribution Over Time')
        
        plt.tight_layout()
        return fig
    
    def save_trend_analysis(self, filename: str = "trend_analysis.png"):
        """
        Create and save trend analysis visualization.
        
        Args:
            filename (str): Output filename
        """
        fig = self.create_trend_visualizations()
        filepath = os.path.join(self.output_dir, filename)
        fig.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Trend analysis plot saved to: {filepath}")
        plt.close(fig)
    
    def generate_trend_report(self) -> Dict:
        """
        Generate comprehensive trend analysis report.
        
        Returns:
            dict: Complete trend analysis results
        """
        if self.data is None:
            raise ValueError("Data not prepared. Call prepare_temporal_data() first.")
        
        print("📈 Analyzing temporal trends...")
        
        # Perform all analyses
        yearly_results = self.analyze_yearly_trends()
        monthly_results = self.analyze_monthly_patterns()
        tsunami_results = self.analyze_tsunami_trends()
        risk_results = self.analyze_risk_level_trends()
        
        # Create comprehensive report
        report = {
            'analysis_summary': {
                'total_earthquakes': len(self.data),
                'date_range': f"{self.data['Year'].min()}-{self.data['Year'].max()}",
                'analysis_date': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
            },
            'yearly_trends': yearly_results,
            'monthly_patterns': monthly_results,
            'tsunami_analysis': tsunami_results,
            'risk_trends': risk_results
        }
        
        return report
    
    def print_trend_summary(self, report: Dict):
        """Print a summary of trend analysis results."""
        print("\n" + "="*60)
        print("📊 EARTHQUAKE TEMPORAL TRENDS SUMMARY")
        print("="*60)
        
        summary = report['analysis_summary']
        print(f"📅 Analysis Period: {summary['date_range']}")
        print(f"📈 Total Earthquakes: {summary['total_earthquakes']:,}")
        
        # Yearly trends
        yearly = report['yearly_trends']
        print(f"\n🗓️ YEARLY TRENDS:")
        for metric, trend in yearly['trend_analysis'].items():
            direction = "📈" if trend['trend_direction'] == 'increasing' else "📉"
            significance = "***" if trend['significant'] else ""
            print(f"   {direction} {metric.replace('_', ' ').title()}: {trend['trend_direction']} {significance}")
            print(f"      Slope: {trend['slope']:.4f}, R²: {trend['r_squared']:.3f}, p-value: {trend['p_value']:.4f}")
        
        # Monthly patterns
        monthly = report['monthly_patterns']
        print(f"\n📅 SEASONAL PATTERNS:")
        seasonality = monthly['seasonality_test']
        if seasonality['is_seasonal']:
            print("   🌪️ Significant seasonal pattern detected")
            print(f"   📊 Peak Month: {monthly['peak_month']}")
            print(f"   📊 Lowest Month: {monthly['lowest_month']}")
        else:
            print("   ➡️ No significant seasonal pattern detected")
        
        # Tsunami analysis
        tsunami = report['tsunami_analysis']
        if tsunami['total_tsunami_events'] > 0:
            print(f"\n🌊 TSUNAMI ANALYSIS:")
            print(f"   🌊 Total Tsunami Events: {tsunami['total_tsunami_events']}")
            print(f"   📊 Tsunami Percentage: {tsunami['tsunami_percentage']:.2f}%")
            
            trend = tsunami['trend_analysis']
            direction = "📈" if trend['trend_direction'] == 'increasing' else "📉"
            significance = "***" if trend['significant'] else ""
            print(f"   {direction} Tsunami Trend: {trend['trend_direction']} {significance}")
        else:
            print(f"\n🌊 TSUNAMI ANALYSIS: No tsunami events found")


def analyze_earthquake_trends(data: pd.DataFrame, output_dir: str = "outputs") -> Dict:
    """
    Convenience function to perform complete trend analysis.
    
    Args:
        data (pd.DataFrame): Earthquake data
        output_dir (str): Output directory
        
    Returns:
        dict: Complete trend analysis report
    """
    analyzer = EarthquakeTrendsAnalyzer(output_dir)
    analyzer.prepare_temporal_data(data)
    
    # Generate report
    report = analyzer.generate_trend_report()
    
    # Save visualization
    analyzer.save_trend_analysis()
    
    # Print summary
    analyzer.print_trend_summary(report)
    
    return report


if __name__ == "__main__":
    # Test trends analysis with sample data
    print("🧪 Testing Earthquake Trends Analyzer...")
    
    # Create sample temporal data
    np.random.seed(42)
    n_samples = 500
    
    # Generate years with trend
    years = np.random.choice(range(2000, 2024), n_samples)
    months = np.random.choice(range(1, 13), n_samples)
    
    sample_data = pd.DataFrame({
        'Year': years,
        'Month': months,
        'magnitude': np.random.uniform(3.0, 8.0, n_samples),
        'depth': np.random.uniform(1, 300, n_samples),
        'latitude': np.random.uniform(35.0, 42.0, n_samples),
        'longitude': np.random.uniform(25.0, 45.0, n_samples),
        'tsunami': np.random.choice([0, 1], n_samples, p=[0.92, 0.08]),
        'risk_score': np.random.uniform(0, 1, n_samples),
        'risk_level': np.random.choice(['Low', 'Medium', 'High'], n_samples, p=[0.5, 0.3, 0.2])
    })
    
    try:
        report = analyze_earthquake_trends(sample_data, "test_outputs")
        print(f"✅ Trend analysis completed successfully")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure all required packages are installed")