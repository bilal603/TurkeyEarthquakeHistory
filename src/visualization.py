"""
Visualization Module for Earthquake Risk Analysis

This module creates interactive visualizations including:
- Interactive maps with risk-based color coding (Folium & Plotly)
- Geographic distribution plots
- Risk level visualizations
- Statistical charts
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from folium import plugins
import os
from typing import Optional, Dict, List, Tuple


class EarthquakeVisualizer:
    """Class to create various visualizations for earthquake data."""
    
    def __init__(self, output_dir: str = "outputs"):
        """
        Initialize the visualizer.
        
        Args:
            output_dir (str): Directory to save visualization files
        """
        self.output_dir = output_dir
        self.color_map = {
            'Low': '#2E8B57',      # Sea Green
            'Medium': '#FF8C00',   # Dark Orange  
            'High': '#DC143C'      # Crimson
        }
        self.risk_colors = ['#2E8B57', '#FF8C00', '#DC143C']  # Low, Medium, High
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Set style for matplotlib/seaborn
        plt.style.use('default')
        sns.set_palette("husl")
    
    def create_interactive_folium_map(self, 
                                    data: pd.DataFrame, 
                                    center_lat: float = None,
                                    center_lon: float = None,
                                    zoom_start: int = 6) -> folium.Map:
        """
        Create an interactive Folium map with earthquake data.
        
        Args:
            data (pd.DataFrame): Earthquake data with risk analysis
            center_lat (float): Center latitude for map
            center_lon (float): Center longitude for map
            zoom_start (int): Initial zoom level
            
        Returns:
            folium.Map: Interactive map object
        """
        # Calculate center if not provided
        if center_lat is None:
            center_lat = data['latitude'].mean()
        if center_lon is None:
            center_lon = data['longitude'].mean()
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=zoom_start,
            tiles='OpenStreetMap'
        )
        
        # Add different tile layers
        folium.TileLayer('cartodb positron').add_to(m)
        folium.TileLayer('cartodb dark_matter').add_to(m)
        
        # Create marker clusters for different risk levels
        risk_groups = {
            'High': folium.plugins.MarkerCluster(name='High Risk', overlay=True),
            'Medium': folium.plugins.MarkerCluster(name='Medium Risk', overlay=True), 
            'Low': folium.plugins.MarkerCluster(name='Low Risk', overlay=True)
        }
        
        # Add markers for each earthquake
        for idx, row in data.iterrows():
            # Determine marker properties based on risk level
            risk_level = row['risk_level']
            color = self.color_map[risk_level]
            
            # Create popup with earthquake details
            popup_text = f"""
            <b>Earthquake Details</b><br>
            <b>Date:</b> {row.get('Date', 'N/A')}<br>
            <b>Magnitude:</b> {row['magnitude']:.1f}<br>
            <b>Depth:</b> {row['depth']:.1f} km<br>
            <b>Risk Level:</b> <span style="color:{color}"><b>{risk_level}</b></span><br>
            <b>Risk Score:</b> {row['risk_score']:.3f}<br>
            <b>Tsunami:</b> {'Yes' if row['tsunami'] else 'No'}<br>
            <b>Location:</b> ({row['latitude']:.3f}, {row['longitude']:.3f})
            """
            
            # Create marker
            marker = folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=max(3, row['magnitude']),  # Size based on magnitude
                popup=folium.Popup(popup_text, max_width=300),
                tooltip=f"Mag {row['magnitude']:.1f} - {risk_level} Risk",
                color='black',
                fillColor=color,
                weight=1,
                fillOpacity=0.7
            )
            
            # Add to appropriate risk group
            risk_groups[risk_level].add_child(marker)
        
        # Add clusters to map
        for cluster in risk_groups.values():
            cluster.add_to(m)
        
        # Add layer control
        folium.LayerControl().add_to(m)
        
        # Add a legend
        legend_html = f"""
        <div style="position: fixed; 
                    top: 10px; right: 10px; width: 200px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px">
        <h4>Earthquake Risk Levels</h4>
        <p><span style="color:{self.color_map['High']};">●</span> High Risk</p>
        <p><span style="color:{self.color_map['Medium']};">●</span> Medium Risk</p>
        <p><span style="color:{self.color_map['Low']};">●</span> Low Risk</p>
        <p><small>Marker size = Magnitude</small></p>
        </div>
        """
        m.get_root().html.add_child(folium.Element(legend_html))
        
        return m
    
    def save_folium_map(self, data: pd.DataFrame, filename: str = "earthquake_risk_map.html"):
        """
        Create and save interactive Folium map.
        
        Args:
            data (pd.DataFrame): Earthquake data
            filename (str): Output filename
        """
        map_obj = self.create_interactive_folium_map(data)
        filepath = os.path.join(self.output_dir, filename)
        map_obj.save(filepath)
        print(f"✓ Interactive map saved to: {filepath}")
        return filepath
    
    def create_plotly_scatter_map(self, data: pd.DataFrame) -> go.Figure:
        """
        Create Plotly scatter map visualization.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            go.Figure: Plotly figure object
        """
        fig = px.scatter_mapbox(
            data,
            lat='latitude',
            lon='longitude', 
            color='risk_level',
            size='magnitude',
            hover_data=['magnitude', 'depth', 'tsunami', 'risk_score'],
            color_discrete_map=self.color_map,
            mapbox_style='open-street-map',
            zoom=5,
            title='Earthquake Risk Distribution Map',
            labels={'risk_level': 'Risk Level'},
            size_max=20
        )
        
        fig.update_layout(
            mapbox=dict(
                center=dict(
                    lat=data['latitude'].mean(),
                    lon=data['longitude'].mean()
                )
            ),
            width=1000,
            height=600,
            title_x=0.5
        )
        
        return fig
    
    def create_risk_distribution_plots(self, data: pd.DataFrame) -> go.Figure:
        """
        Create risk level distribution visualizations.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            go.Figure: Combined plotly figure
        """
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=[
                'Risk Level Distribution',
                'Risk Score Distribution', 
                'Risk by Magnitude',
                'Risk by Tsunami Occurrence'
            ],
            specs=[[{"type": "pie"}, {"type": "histogram"}],
                   [{"type": "box"}, {"type": "bar"}]]
        )
        
        # 1. Pie chart for risk distribution
        risk_counts = data['risk_level'].value_counts()
        fig.add_trace(
            go.Pie(
                labels=risk_counts.index,
                values=risk_counts.values,
                marker_colors=[self.color_map[level] for level in risk_counts.index],
                name="Risk Distribution"
            ),
            row=1, col=1
        )
        
        # 2. Histogram of risk scores
        fig.add_trace(
            go.Histogram(
                x=data['risk_score'],
                nbinsx=30,
                name="Risk Score",
                marker_color='lightblue',
                opacity=0.7
            ),
            row=1, col=2
        )
        
        # 3. Box plot of magnitude by risk level
        for risk_level in ['Low', 'Medium', 'High']:
            risk_data = data[data['risk_level'] == risk_level]
            fig.add_trace(
                go.Box(
                    y=risk_data['magnitude'],
                    name=risk_level,
                    marker_color=self.color_map[risk_level]
                ),
                row=2, col=1
            )
        
        # 4. Bar chart for tsunami vs non-tsunami risk
        tsunami_risk = data.groupby(['tsunami', 'risk_level']).size().reset_index(name='count')
        tsunami_labels = {0: 'No Tsunami', 1: 'Tsunami'}
        
        for tsunami_val in [0, 1]:
            tsunami_subset = tsunami_risk[tsunami_risk['tsunami'] == tsunami_val]
            fig.add_trace(
                go.Bar(
                    x=tsunami_subset['risk_level'],
                    y=tsunami_subset['count'],
                    name=tsunami_labels[tsunami_val],
                    text=tsunami_subset['count'],
                    textposition='auto'
                ),
                row=2, col=2
            )
        
        # Update layout
        fig.update_layout(
            height=800,
            title_text="Earthquake Risk Analysis Dashboard",
            title_x=0.5,
            showlegend=True
        )
        
        return fig
    
    def create_magnitude_depth_scatter(self, data: pd.DataFrame) -> go.Figure:
        """
        Create scatter plot of magnitude vs depth colored by risk.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            go.Figure: Plotly figure
        """
        fig = px.scatter(
            data,
            x='depth',
            y='magnitude',
            color='risk_level',
            size='risk_score',
            hover_data=['tsunami', 'risk_score'],
            color_discrete_map=self.color_map,
            title='Earthquake Magnitude vs Depth by Risk Level',
            labels={
                'depth': 'Depth (km)',
                'magnitude': 'Magnitude',
                'risk_level': 'Risk Level'
            }
        )
        
        fig.update_layout(
            width=800,
            height=600,
            title_x=0.5
        )
        
        return fig
    
    def save_plotly_visualizations(self, data: pd.DataFrame):
        """
        Create and save all Plotly visualizations.
        
        Args:
            data (pd.DataFrame): Earthquake data
        """
        print("🎨 Creating Plotly visualizations...")
        
        # Scatter map
        scatter_map = self.create_plotly_scatter_map(data)
        scatter_path = os.path.join(self.output_dir, "plotly_scatter_map.html")
        scatter_map.write_html(scatter_path)
        print(f"✓ Plotly scatter map saved to: {scatter_path}")
        
        # Risk distribution plots
        risk_plots = self.create_risk_distribution_plots(data)
        risk_path = os.path.join(self.output_dir, "risk_distribution_dashboard.html")
        risk_plots.write_html(risk_path)
        print(f"✓ Risk distribution dashboard saved to: {risk_path}")
        
        # Magnitude vs depth scatter
        mag_depth = self.create_magnitude_depth_scatter(data)
        mag_depth_path = os.path.join(self.output_dir, "magnitude_depth_scatter.html")
        mag_depth.write_html(mag_depth_path)
        print(f"✓ Magnitude vs depth scatter saved to: {mag_depth_path}")
    
    def create_static_summary_plot(self, data: pd.DataFrame) -> plt.Figure:
        """
        Create static summary plots using matplotlib/seaborn.
        
        Args:
            data (pd.DataFrame): Earthquake data
            
        Returns:
            plt.Figure: Matplotlib figure
        """
        fig, axes = plt.subplots(2, 3, figsize=(18, 12))
        fig.suptitle('Earthquake Risk Analysis Summary', fontsize=16, fontweight='bold')
        
        # 1. Risk level counts
        risk_counts = data['risk_level'].value_counts()
        colors = [self.color_map[level] for level in risk_counts.index]
        axes[0, 0].pie(risk_counts.values, labels=risk_counts.index, colors=colors, autopct='%1.1f%%')
        axes[0, 0].set_title('Risk Level Distribution')
        
        # 2. Risk score histogram
        axes[0, 1].hist(data['risk_score'], bins=30, alpha=0.7, color='skyblue', edgecolor='black')
        axes[0, 1].set_title('Risk Score Distribution')
        axes[0, 1].set_xlabel('Risk Score')
        axes[0, 1].set_ylabel('Frequency')
        
        # 3. Magnitude vs Risk Level boxplot
        risk_order = ['Low', 'Medium', 'High']
        box_colors = [self.color_map[level] for level in risk_order]
        box_data = [data[data['risk_level'] == level]['magnitude'].values for level in risk_order]
        bp = axes[0, 2].boxplot(box_data, labels=risk_order, patch_artist=True)
        for patch, color in zip(bp['boxes'], box_colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        axes[0, 2].set_title('Magnitude Distribution by Risk Level')
        axes[0, 2].set_ylabel('Magnitude')
        
        # 4. Depth vs Risk Level boxplot  
        box_data_depth = [data[data['risk_level'] == level]['depth'].values for level in risk_order]
        bp2 = axes[1, 0].boxplot(box_data_depth, labels=risk_order, patch_artist=True)
        for patch, color in zip(bp2['boxes'], box_colors):
            patch.set_facecolor(color)
            patch.set_alpha(0.7)
        axes[1, 0].set_title('Depth Distribution by Risk Level')
        axes[1, 0].set_ylabel('Depth (km)')
        
        # 5. Tsunami risk comparison
        tsunami_risk = data.groupby(['tsunami', 'risk_level']).size().unstack(fill_value=0)
        tsunami_risk.plot(kind='bar', ax=axes[1, 1], color=[self.color_map[col] for col in tsunami_risk.columns])
        axes[1, 1].set_title('Risk Distribution: Tsunami vs Non-Tsunami')
        axes[1, 1].set_xlabel('Tsunami (0=No, 1=Yes)')
        axes[1, 1].set_ylabel('Count')
        axes[1, 1].legend(title='Risk Level')
        axes[1, 1].tick_params(axis='x', rotation=0)
        
        # 6. Scatter: Magnitude vs Depth colored by risk
        for risk_level in risk_order:
            risk_data = data[data['risk_level'] == risk_level]
            axes[1, 2].scatter(
                risk_data['depth'], 
                risk_data['magnitude'],
                c=self.color_map[risk_level],
                label=risk_level,
                alpha=0.6,
                s=30
            )
        axes[1, 2].set_title('Magnitude vs Depth by Risk Level')
        axes[1, 2].set_xlabel('Depth (km)')
        axes[1, 2].set_ylabel('Magnitude')
        axes[1, 2].legend()
        
        plt.tight_layout()
        return fig
    
    def save_static_plots(self, data: pd.DataFrame, filename: str = "earthquake_summary.png"):
        """
        Create and save static summary plots.
        
        Args:
            data (pd.DataFrame): Earthquake data
            filename (str): Output filename
        """
        fig = self.create_static_summary_plot(data)
        filepath = os.path.join(self.output_dir, filename)
        fig.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Static summary plot saved to: {filepath}")
        plt.close(fig)
    
    def generate_all_visualizations(self, data: pd.DataFrame):
        """
        Generate all visualization types.
        
        Args:
            data (pd.DataFrame): Earthquake data with risk analysis
        """
        print("🎨 Generating all visualizations...")
        
        # Interactive Folium map
        self.save_folium_map(data)
        
        # Plotly visualizations  
        self.save_plotly_visualizations(data)
        
        # Static matplotlib plots
        self.save_static_plots(data)
        
        print(f"✅ All visualizations saved to: {self.output_dir}/")


def create_earthquake_visualizations(data: pd.DataFrame, output_dir: str = "outputs") -> str:
    """
    Convenience function to create all earthquake visualizations.
    
    Args:
        data (pd.DataFrame): Earthquake data with risk analysis
        output_dir (str): Output directory
        
    Returns:
        str: Output directory path
    """
    visualizer = EarthquakeVisualizer(output_dir)
    visualizer.generate_all_visualizations(data)
    return output_dir


if __name__ == "__main__":
    # Test visualization with sample data
    print("🧪 Testing Earthquake Visualizer...")
    
    # Create sample data
    np.random.seed(42)
    n_samples = 100
    
    sample_data = pd.DataFrame({
        'magnitude': np.random.uniform(3.0, 8.0, n_samples),
        'depth': np.random.uniform(1, 300, n_samples),
        'latitude': np.random.uniform(35.0, 42.0, n_samples),
        'longitude': np.random.uniform(25.0, 45.0, n_samples),
        'tsunami': np.random.choice([0, 1], n_samples, p=[0.9, 0.1]),
        'risk_score': np.random.uniform(0, 1, n_samples),
        'risk_level': np.random.choice(['Low', 'Medium', 'High'], n_samples, p=[0.5, 0.3, 0.2])
    })
    
    try:
        output_path = create_earthquake_visualizations(sample_data, "test_outputs")
        print(f"✅ Test visualizations created in: {output_path}")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("💡 Make sure all required packages are installed")