"""
Streamlit Dashboard Application for Earthquake Risk Analysis

This module creates an interactive web dashboard for exploring earthquake data,
risk analysis, visualizations, and temporal trends using Streamlit.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import folium_static
import sys
import os
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Add src directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__)))

# Import our custom modules
try:
    from data_loader import EarthquakeDataLoader, load_earthquake_data
    from risk_calculator import EarthquakeRiskCalculator, calculate_earthquake_risk
    from visualization import EarthquakeVisualizer
    from trends import EarthquakeTrendsAnalyzer, analyze_earthquake_trends
except ImportError as e:
    st.error(f"Error importing modules: {e}")
    st.stop()


# Page configuration
st.set_page_config(
    page_title="🌍 Earthquake Risk Analysis Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .risk-high {
        color: #DC143C;
        font-weight: bold;
    }
    .risk-medium {
        color: #FF8C00;
        font-weight: bold;
    }
    .risk-low {
        color: #2E8B57;
        font-weight: bold;
    }
    .sidebar-content {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    """Load and cache earthquake data."""
    try:
        data, summary = load_earthquake_data("data/earthquake_data_tsunami.csv")
        return data, summary
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return None, None


@st.cache_data
def calculate_risk_analysis(data):
    """Calculate and cache risk analysis."""
    try:
        risk_data = calculate_earthquake_risk(data)
        return risk_data
    except Exception as e:
        st.error(f"Error calculating risk: {e}")
        return data


def create_risk_metrics(data):
    """Create risk metrics display."""
    risk_counts = data['risk_level'].value_counts()
    total = len(data)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📊 Total Earthquakes",
            value=f"{total:,}",
            help="Total number of earthquake records in the dataset"
        )
    
    with col2:
        high_count = risk_counts.get('High', 0)
        high_pct = (high_count / total) * 100
        st.metric(
            label="🔴 High Risk",
            value=f"{high_count:,}",
            delta=f"{high_pct:.1f}%",
            help="Number and percentage of high-risk earthquakes"
        )
    
    with col3:
        medium_count = risk_counts.get('Medium', 0)
        medium_pct = (medium_count / total) * 100
        st.metric(
            label="🟡 Medium Risk", 
            value=f"{medium_count:,}",
            delta=f"{medium_pct:.1f}%",
            help="Number and percentage of medium-risk earthquakes"
        )
    
    with col4:
        low_count = risk_counts.get('Low', 0)
        low_pct = (low_count / total) * 100
        st.metric(
            label="🟢 Low Risk",
            value=f"{low_count:,}",
            delta=f"{low_pct:.1f}%",
            help="Number and percentage of low-risk earthquakes"
        )


def create_interactive_map(data):
    """Create interactive earthquake map."""
    st.subheader("🗺️ Interactive Earthquake Risk Map")
    
    # Map controls
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.write("**Map Controls:**")
        
        # Risk level filter
        risk_levels = st.multiselect(
            "Select Risk Levels",
            options=['Low', 'Medium', 'High'],
            default=['Low', 'Medium', 'High']
        )
        
        # Magnitude filter
        mag_range = st.slider(
            "Magnitude Range",
            min_value=float(data['magnitude'].min()),
            max_value=float(data['magnitude'].max()),
            value=(float(data['magnitude'].min()), float(data['magnitude'].max())),
            step=0.1
        )
        
        # Tsunami filter
        show_tsunami = st.checkbox("Show only tsunami events", value=False)
    
    # Filter data
    filtered_data = data[
        (data['risk_level'].isin(risk_levels)) &
        (data['magnitude'] >= mag_range[0]) &
        (data['magnitude'] <= mag_range[1])
    ]
    
    if show_tsunami:
        filtered_data = filtered_data[filtered_data['tsunami'] == 1]
    
    with col1:
        if len(filtered_data) > 0:
            # Create Plotly map
            color_map = {'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'}
            
            fig = px.scatter_mapbox(
                filtered_data,
                lat='latitude',
                lon='longitude',
                color='risk_level',
                size='magnitude',
                hover_data=['magnitude', 'depth', 'tsunami', 'risk_score'],
                color_discrete_map=color_map,
                mapbox_style='open-street-map',
                zoom=5,
                height=600,
                title=f"Earthquake Locations ({len(filtered_data):,} earthquakes)"
            )
            
            fig.update_layout(
                mapbox=dict(
                    center=dict(
                        lat=filtered_data['latitude'].mean(),
                        lon=filtered_data['longitude'].mean()
                    )
                ),
                margin={"r":0,"t":30,"l":0,"b":0}
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            st.info(f"📍 Showing {len(filtered_data):,} earthquakes out of {len(data):,} total")
        else:
            st.warning("No earthquakes match the selected filters.")


def create_risk_analysis_charts(data):
    """Create risk analysis visualizations."""
    st.subheader("📈 Risk Analysis Dashboard")
    
    tab1, tab2, tab3 = st.tabs(["Risk Distribution", "Magnitude Analysis", "Depth Analysis"])
    
    with tab1:
        col1, col2 = st.columns(2)
        
        with col1:
            # Risk level pie chart
            risk_counts = data['risk_level'].value_counts()
            colors = ['#DC143C', '#FF8C00', '#2E8B57']
            
            fig_pie = go.Figure(data=[go.Pie(
                labels=risk_counts.index,
                values=risk_counts.values,
                marker_colors=colors,
                hole=0.4
            )])
            fig_pie.update_layout(title="Risk Level Distribution", height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Risk score histogram
            fig_hist = px.histogram(
                data,
                x='risk_score',
                nbins=30,
                title="Risk Score Distribution",
                labels={'risk_score': 'Risk Score', 'count': 'Frequency'}
            )
            fig_hist.update_layout(height=400)
            st.plotly_chart(fig_hist, use_container_width=True)
    
    with tab2:
        col1, col2 = st.columns(2)
        
        with col1:
            # Box plot: Magnitude by risk level
            fig_box = px.box(
                data,
                x='risk_level',
                y='magnitude',
                color='risk_level',
                color_discrete_map={'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'},
                title="Magnitude Distribution by Risk Level"
            )
            fig_box.update_layout(height=400)
            st.plotly_chart(fig_box, use_container_width=True)
        
        with col2:
            # Scatter: Magnitude vs Risk Score
            fig_scatter = px.scatter(
                data,
                x='magnitude',
                y='risk_score',
                color='risk_level',
                size='depth',
                hover_data=['tsunami'],
                color_discrete_map={'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'},
                title="Magnitude vs Risk Score"
            )
            fig_scatter.update_layout(height=400)
            st.plotly_chart(fig_scatter, use_container_width=True)
    
    with tab3:
        col1, col2 = st.columns(2)
        
        with col1:
            # Depth distribution by risk level
            fig_depth_box = px.box(
                data,
                x='risk_level',
                y='depth',
                color='risk_level',
                color_discrete_map={'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'},
                title="Depth Distribution by Risk Level"
            )
            fig_depth_box.update_layout(height=400)
            st.plotly_chart(fig_depth_box, use_container_width=True)
        
        with col2:
            # Magnitude vs Depth scatter
            fig_mag_depth = px.scatter(
                data,
                x='depth',
                y='magnitude',
                color='risk_level',
                size='risk_score',
                hover_data=['tsunami'],
                color_discrete_map={'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'},
                title="Magnitude vs Depth"
            )
            fig_mag_depth.update_layout(height=400)
            st.plotly_chart(fig_mag_depth, use_container_width=True)


def create_temporal_analysis(data):
    """Create temporal trend analysis."""
    st.subheader("📅 Temporal Trends Analysis")
    
    try:
        # Prepare temporal data
        analyzer = EarthquakeTrendsAnalyzer()
        analyzer.prepare_temporal_data(data)
        
        # Get analysis results
        yearly_results = analyzer.analyze_yearly_trends()
        monthly_results = analyzer.analyze_monthly_patterns()
        tsunami_results = analyzer.analyze_tsunami_trends()
        
        tab1, tab2, tab3 = st.tabs(["Yearly Trends", "Monthly Patterns", "Tsunami Analysis"])
        
        with tab1:
            yearly_data = yearly_results['yearly_data']
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Yearly earthquake count
                fig_yearly = px.line(
                    yearly_data,
                    x='Year',
                    y='earthquake_count',
                    title="Annual Earthquake Frequency",
                    markers=True
                )
                fig_yearly.update_layout(height=400)
                st.plotly_chart(fig_yearly, use_container_width=True)
            
            with col2:
                # Average magnitude trend
                fig_mag_trend = px.line(
                    yearly_data,
                    x='Year',
                    y='avg_magnitude',
                    title="Annual Average Magnitude",
                    markers=True,
                    color_discrete_sequence=['orange']
                )
                fig_mag_trend.update_layout(height=400)
                st.plotly_chart(fig_mag_trend, use_container_width=True)
            
            # Trend analysis summary
            st.write("**📊 Trend Analysis Summary:**")
            for metric, trend in yearly_results['trend_analysis'].items():
                direction_emoji = "📈" if trend['trend_direction'] == 'increasing' else "📉"
                significance = " (Significant)" if trend['significant'] else " (Not significant)"
                st.write(f"{direction_emoji} **{metric.replace('_', ' ').title()}**: {trend['trend_direction']}{significance}")
        
        with tab2:
            monthly_data = monthly_results['monthly_data']
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Monthly distribution
                fig_monthly = px.bar(
                    monthly_data,
                    x='month_name',
                    y='earthquake_count',
                    title="Monthly Earthquake Distribution",
                    color='earthquake_count',
                    color_continuous_scale='viridis'
                )
                fig_monthly.update_layout(height=400)
                st.plotly_chart(fig_monthly, use_container_width=True)
            
            with col2:
                # Seasonal index
                fig_seasonal = px.bar(
                    monthly_data,
                    x='month_name',
                    y='seasonal_index',
                    title="Seasonal Index by Month",
                    color='seasonal_index',
                    color_continuous_scale='RdYlBu_r'
                )
                fig_seasonal.add_hline(y=100, line_dash="dash", line_color="red", 
                                     annotation_text="Average (100)")
                fig_seasonal.update_layout(height=400)
                st.plotly_chart(fig_seasonal, use_container_width=True)
            
            # Seasonality test results
            seasonality = monthly_results['seasonality_test']
            if seasonality['is_seasonal']:
                st.success(f"🌪️ **Seasonal Pattern Detected** - Peak: {monthly_results['peak_month']}, Lowest: {monthly_results['lowest_month']}")
            else:
                st.info("➡️ **No Significant Seasonal Pattern** detected in the data")
        
        with tab3:
            if tsunami_results['total_tsunami_events'] > 0:
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    tsunami_yearly = tsunami_results['yearly_tsunami_data']
                    
                    # Yearly tsunami events
                    fig_tsunami = px.bar(
                        tsunami_yearly,
                        x='Year',
                        y='tsunami_count',
                        title="Annual Tsunami Events",
                        color='tsunami_count',
                        color_continuous_scale='Reds'
                    )
                    fig_tsunami.update_layout(height=400)
                    st.plotly_chart(fig_tsunami, use_container_width=True)
                
                with col2:
                    # Tsunami statistics
                    st.write("**🌊 Tsunami Statistics:**")
                    st.metric("Total Events", tsunami_results['total_tsunami_events'])
                    st.metric("Percentage", f"{tsunami_results['tsunami_percentage']:.2f}%")
                    
                    mag_stats = tsunami_results['magnitude_statistics']
                    st.write("**📊 Tsunami Magnitude Stats:**")
                    st.write(f"Mean: {mag_stats['mean_magnitude']:.2f}")
                    st.write(f"Max: {mag_stats['max_magnitude']:.2f}")
                
                # Tsunami vs non-tsunami comparison
                if 'tsunami_vs_non_tsunami' in tsunami_results:
                    comparison = tsunami_results['tsunami_vs_non_tsunami']
                    if comparison.get('significantly_different', False):
                        st.success("📊 **Significant Difference** found between tsunami and non-tsunami earthquake magnitudes")
                    else:
                        st.info("📊 **No Significant Difference** found between tsunami and non-tsunami earthquake magnitudes")
            else:
                st.info("🌊 No tsunami events found in the dataset")
    
    except Exception as e:
        st.error(f"Error in temporal analysis: {e}")


def create_data_explorer(data):
    """Create data exploration interface."""
    st.subheader("🔍 Data Explorer")
    
    col1, col2 = st.columns([2, 1])
    
    with col2:
        st.write("**Filter Options:**")
        
        # Year range filter
        year_range = st.slider(
            "Year Range",
            min_value=int(data['Year'].min()),
            max_value=int(data['Year'].max()),
            value=(int(data['Year'].min()), int(data['Year'].max()))
        )
        
        # Risk level filter
        risk_filter = st.multiselect(
            "Risk Levels",
            options=['Low', 'Medium', 'High'],
            default=['Low', 'Medium', 'High']
        )
        
        # Magnitude filter
        mag_filter = st.slider(
            "Minimum Magnitude",
            min_value=float(data['magnitude'].min()),
            max_value=float(data['magnitude'].max()),
            value=float(data['magnitude'].min()),
            step=0.1
        )
        
        # Show only tsunami events
        tsunami_only = st.checkbox("Tsunami events only")
    
    # Apply filters
    filtered_data = data[
        (data['Year'] >= year_range[0]) &
        (data['Year'] <= year_range[1]) &
        (data['risk_level'].isin(risk_filter)) &
        (data['magnitude'] >= mag_filter)
    ]
    
    if tsunami_only:
        filtered_data = filtered_data[filtered_data['tsunami'] == 1]
    
    with col1:
        st.write(f"**Showing {len(filtered_data):,} out of {len(data):,} earthquakes**")
        
        # Display filtered data
        display_columns = ['Year', 'Month', 'magnitude', 'depth', 'latitude', 'longitude', 
                          'tsunami', 'risk_score', 'risk_level']
        
        # Format the dataframe for display
        display_data = filtered_data[display_columns].copy()
        display_data['risk_score'] = display_data['risk_score'].round(3)
        display_data['magnitude'] = display_data['magnitude'].round(2)
        display_data['depth'] = display_data['depth'].round(2)
        display_data['latitude'] = display_data['latitude'].round(4)
        display_data['longitude'] = display_data['longitude'].round(4)
        
        st.dataframe(
            display_data,
            height=400,
            use_container_width=True
        )
        
        # Download filtered data
        csv = display_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Filtered Data as CSV",
            data=csv,
            file_name=f"filtered_earthquake_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )


def main():
    """Main Streamlit application."""
    
    # Header
    st.markdown('<h1 class="main-header">🌍 Earthquake Risk Analysis Dashboard</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        st.header("📊 Dashboard Navigation")
        
        page = st.selectbox(
            "Choose Analysis Type",
            ["Overview", "Interactive Map", "Risk Analysis", "Temporal Trends", "Data Explorer"]
        )
        
        st.markdown("---")
        st.header("ℹ️ About This Dashboard")
        st.markdown("""
        This dashboard provides comprehensive analysis of earthquake data including:
        
        - **Risk Assessment**: Normalized risk scoring based on magnitude, depth, and tsunami occurrence
        - **Interactive Mapping**: Geographic visualization of earthquake locations and risk levels
        - **Temporal Analysis**: Trends and patterns over time
        - **Statistical Insights**: Distribution analysis and comparisons
        
        **Data Source**: Global Earthquake-Tsunami Risk Assessment Dataset
        """)
        
        st.markdown("---")
        st.info("💡 **Tip**: Use the filters and controls to explore different aspects of the data!")
        st.markdown('</div>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("🔄 Loading earthquake data..."):
        data, summary = load_data()
    
    if data is None:
        st.error("❌ Failed to load data. Please ensure 'earthquake_data_tsunami.csv' is in the 'data/' directory.")
        st.stop()
    
    # Calculate risk analysis
    with st.spinner("🔄 Calculating risk analysis..."):
        data = calculate_risk_analysis(data)
    
    # Display content based on selected page
    if page == "Overview":
        st.header("📊 Dataset Overview")
        
        # Key metrics
        create_risk_metrics(data)
        st.markdown("---")
        
        # Dataset summary
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Dataset Statistics")
            stats_data = {
                'Metric': ['Total Earthquakes', 'Date Range', 'Magnitude Range', 'Depth Range', 'Tsunami Events'],
                'Value': [
                    f"{len(data):,}",
                    f"{data['Year'].min()} - {data['Year'].max()}",
                    f"{data['magnitude'].min():.1f} - {data['magnitude'].max():.1f}",
                    f"{data['depth'].min():.1f} - {data['depth'].max():.1f} km",
                    f"{data['tsunami'].sum():,} ({(data['tsunami'].sum()/len(data)*100):.1f}%)"
                ]
            }
            st.table(pd.DataFrame(stats_data))
        
        with col2:
            st.subheader("🌍 Geographic Coverage")
            st.write(f"**Latitude Range**: {data['latitude'].min():.3f}° to {data['latitude'].max():.3f}°")
            st.write(f"**Longitude Range**: {data['longitude'].min():.3f}° to {data['longitude'].max():.3f}°")
            
            # Simple overview map
            fig_overview = px.scatter_mapbox(
                data.sample(min(1000, len(data))),  # Sample for performance
                lat='latitude',
                lon='longitude',
                color='risk_level',
                color_discrete_map={'Low': '#2E8B57', 'Medium': '#FF8C00', 'High': '#DC143C'},
                mapbox_style='open-street-map',
                zoom=2,
                height=300,
                title="Geographic Distribution (Sample)"
            )
            st.plotly_chart(fig_overview, use_container_width=True)
    
    elif page == "Interactive Map":
        create_interactive_map(data)
    
    elif page == "Risk Analysis":
        create_risk_analysis_charts(data)
    
    elif page == "Temporal Trends":
        create_temporal_analysis(data)
    
    elif page == "Data Explorer":
        create_data_explorer(data)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.8rem;">
        🌍 Earthquake Risk Analysis Dashboard | Built with Streamlit, Plotly, and Python
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()