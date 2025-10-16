# 🌍 Earthquake Risk Analysis & Visualization Dashboard

A comprehensive Python project for analyzing earthquake data, calculating risk scores, and creating interactive visualizations. This dashboard provides insights into earthquake patterns, risk assessment, and temporal trends using real earthquake data.

## 🚀 Features

- **📊 Data Loading & Processing**: Robust data loading with validation and cleaning
- **⚠️ Risk Assessment**: Normalized risk scoring based on magnitude, depth, and tsunami occurrence
- **🗺️ Interactive Maps**: Geographic visualization with Folium and Plotly
- **📈 Trend Analysis**: Temporal patterns, seasonality, and statistical analysis
- **🎨 Rich Visualizations**: Static and interactive charts using Matplotlib, Seaborn, and Plotly
- **🌐 Streamlit Dashboard**: Complete web interface for data exploration

## 📁 Project Structure

```
TurkeyEarthquakeHistory/
├── src/
│   ├── data_loader.py      # Data loading and preprocessing
│   ├── risk_calculator.py  # Risk scoring algorithm
│   ├── visualization.py    # Interactive and static visualizations
│   ├── trends.py          # Temporal trend analysis
│   └── app.py             # Streamlit dashboard application
├── data/
│   └── earthquake_data_tsunami.csv  # Your earthquake dataset (place here)
├── outputs/               # Generated visualizations (auto-created)
├── requirements.txt       # Python dependencies
├── README.md             # This file

```

## 🛠️ Installation & Setup

You can run this project in two ways: **using Docker (recommended)** or **local Python installation**.

### 🐳 Option 1: Docker Installation (Recommended)

#### Prerequisites

- Docker and Docker Compose installed
- Your `earthquake_data_tsunami.csv` file

#### Quick Start with Docker

```bash
# 1. Clone or download the project
git clone <your-repository-url>
cd TurkeyEarthquakeHistory

# 2. Place your data file
cp /path/to/your/earthquake_data_tsunami.csv data/

# 3. Run with Docker Compose (easiest)
docker-compose up -d

# 4. Access the dashboard
# Open http://localhost:8501 in your browser
```

#### Alternative Docker Commands

```bash
# Build the image
docker build -t earthquake-app .

# Run Streamlit dashboard
docker run -p 8501:8501 -v ./data:/app/data -v ./outputs:/app/outputs earthquake-app

# Run batch analysis
docker run -v ./data:/app/data -v ./outputs:/app/outputs earthquake-app analysis

# Interactive shell
docker run -it -v ./data:/app/data earthquake-app shell

# Run tests
docker run earthquake-app test
```

### 🐍 Option 2: Local Python Installation

#### Prerequisites

- Python 3.8 or higher
- pip package manager

#### Step 1: Clone or Download the Project

```bash
# If using git (optional)
git clone <your-repository-url>
cd TurkeyEarthquakeHistory
```

#### Step 2: Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv earthquake_env

# Activate virtual environment
# On macOS/Linux:
source earthquake_env/bin/activate
# On Windows:
earthquake_env\Scripts\activate
```

#### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 4: Prepare Your Data

1. Place your `earthquake_data_tsunami.csv` file in the `data/` directory
2. Ensure the CSV contains these columns:
   - `magnitude`, `depth`, `latitude`, `longitude`
   - `cdi`, `mmi`, `sig`, `nst`, `gap`, `dmin`
   - `Year`, `Month`, `tsunami`

## 🚀 Usage

### 🐳 Docker Usage (Recommended)

#### Run Streamlit Dashboard

```bash
# Using Docker Compose (easiest)
docker-compose up -d
# Access at http://localhost:8501

# Or using Docker directly
docker run -p 8501:8501 -v ./data:/app/data -v ./outputs:/app/outputs earthquake-app dashboard
```

#### Run Complete Analysis (Batch Mode)

```bash
# Generate all visualizations and analysis reports
docker run -v ./data:/app/data -v ./outputs:/app/outputs earthquake-app analysis
```

#### Interactive Development

```bash
# Start interactive shell for development
docker run -it -v ./data:/app/data -v ./outputs:/app/outputs earthquake-app shell

# Inside the container, you can run:
# python src/data_loader.py
# python src/risk_calculator.py
# streamlit run src/app.py
```

#### Advanced Docker Usage

```bash
# Run with custom port
docker run -p 9000:8501 -e STREAMLIT_PORT=8501 earthquake-app dashboard

# Run tests
docker run earthquake-app test

# Run with different profiles using docker-compose
docker-compose --profile analysis up    # Run batch analysis
docker-compose --profile jupyter up     # Start Jupyter notebook
```

### 🐍 Local Python Usage

#### Option 1: Run the Streamlit Dashboard

```bash
# From the project root directory
streamlit run src/app.py
```

The dashboard will open in your web browser with:

- **Overview**: Dataset statistics and summary
- **Interactive Map**: Geographic earthquake visualization
- **Risk Analysis**: Risk distribution and analysis charts
- **Temporal Trends**: Time-series analysis and patterns
- **Data Explorer**: Filter and explore the dataset

#### Option 2: Run Individual Analysis Scripts

```bash
cd src
python data_loader.py      # Load and analyze data
python risk_calculator.py  # Calculate risk scores
python visualization.py    # Generate visualizations
python trends.py          # Perform trend analysis
```

#### Option 3: Use as Python Modules

```python
from src.data_loader import load_earthquake_data
from src.risk_calculator import calculate_earthquake_risk
from src.visualization import create_earthquake_visualizations
from src.trends import analyze_earthquake_trends

# Load data
data, summary = load_earthquake_data("data/earthquake_data_tsunami.csv")

# Calculate risk scores
risk_data = calculate_earthquake_risk(data)

# Generate visualizations
create_earthquake_visualizations(risk_data, "outputs")

# Analyze trends
trend_report = analyze_earthquake_trends(risk_data, "outputs")
```

## 📊 Risk Scoring Algorithm

The risk assessment uses a weighted combination of factors:

- **Magnitude (60% weight)**: Higher magnitude = higher risk
- **Depth (30% weight)**: Shallower earthquakes = higher risk
- **Tsunami (10% base + 1.5x multiplier)**: Tsunami events get significant risk boost

**Risk Categories:**

- 🟢 **Low Risk**: Score 0.00 - 0.33
- 🟡 **Medium Risk**: Score 0.33 - 0.66
- 🔴 **High Risk**: Score 0.66 - 1.00

## 📈 Analysis Features

### Data Processing

- Automatic data validation and cleaning
- Missing value handling
- Geographic coordinate validation
- Date parsing and temporal feature extraction

### Visualizations Generated

- **Interactive Maps**: Folium and Plotly maps with risk-based coloring
- **Risk Distribution**: Pie charts, histograms, box plots
- **Temporal Trends**: Yearly and monthly pattern analysis
- **Statistical Charts**: Correlation analysis and comparisons

### Trend Analysis

- **Yearly Trends**: Frequency, magnitude, and risk trends over time
- **Seasonal Patterns**: Monthly distribution and seasonality testing
- **Tsunami Analysis**: Special focus on tsunami-generating earthquakes
- **Statistical Testing**: Significance testing for trends and patterns

## 🎨 Generated Outputs

All visualizations are saved to the `outputs/` directory:

- `earthquake_risk_map.html` - Interactive Folium map
- `plotly_scatter_map.html` - Plotly geographic visualization
- `risk_distribution_dashboard.html` - Risk analysis dashboard
- `magnitude_depth_scatter.html` - Magnitude vs depth analysis
- `trend_analysis.png` - Temporal trends summary
- `earthquake_summary.png` - Static overview charts

## 🔧 Customization

### Modify Risk Weights

Edit `src/risk_calculator.py`:

```python
calculator = EarthquakeRiskCalculator()
calculator.magnitude_weight = 0.7  # Default: 0.6
calculator.depth_weight = 0.2      # Default: 0.3
calculator.tsunami_weight = 0.1    # Default: 0.1
```

### Add Custom Visualizations

Extend `src/visualization.py` with new chart types or modify existing ones.

### Dashboard Customization

Modify `src/app.py` to add new pages, filters, or analysis features.

## 🐛 Troubleshooting

### Docker Issues

**Container Build Errors**:

```bash
# Clean build without cache
docker build --no-cache -t earthquake-app .

# Check Docker system info
docker system info
```

**Port Already in Use**:

```bash
# Use different port
docker run -p 9000:8501 earthquake-app dashboard

# Or stop conflicting containers
docker ps
docker stop <container-id>
```

**Volume Mount Issues**:

```bash
# Use absolute paths for volume mounts
docker run -v /absolute/path/to/data:/app/data earthquake-app

# Check file permissions
ls -la data/earthquake_data_tsunami.csv
```

**Container Health Check Failures**:

```bash
# Check container logs
docker logs earthquake-analysis

# Check container health
docker inspect earthquake-analysis
```

### Local Python Issues

**Import Errors**:

```bash
pip install --upgrade -r requirements.txt
```

**Data Loading Errors**:

- Ensure `earthquake_data_tsunami.csv` is in the `data/` directory
- Check that all required columns are present
- Verify CSV formatting and encoding

**Streamlit Issues**:

```bash
# Try running from the project root
streamlit run src/app.py

# Or specify full path
python -m streamlit run src/app.py
```

**Memory Issues with Large Datasets**:

- The dashboard samples large datasets for performance
- Use filtering options to reduce data size
- Consider processing data in chunks for very large files

### General Debugging

**Enable Debug Mode**:

```bash
# Docker with debug
docker run -e PYTHONPATH=/app -e DEBUG=1 earthquake-app shell

# Check container internals
docker exec -it earthquake-analysis /bin/bash
```

## 📋 Dataset Requirements

Your `earthquake_data_tsunami.csv` should contain:

| Column    | Description                  | Type  |
| --------- | ---------------------------- | ----- |
| magnitude | Earthquake magnitude         | float |
| depth     | Depth in kilometers          | float |
| latitude  | Latitude in decimal degrees  | float |
| longitude | Longitude in decimal degrees | float |
| cdi       | Community Internet Intensity | float |
| mmi       | Modified Mercalli Intensity  | float |
| sig       | Significance score           | float |
| nst       | Number of seismic stations   | int   |
| gap       | Largest azimuthal gap        | float |
| dmin      | Horizontal distance          | float |
| Year      | Year of occurrence           | int   |
| Month     | Month of occurrence          | int   |
| tsunami   | Tsunami occurrence (0/1)     | int   |

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is open source. Feel free to use, modify, and distribute according to your needs.

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section above
2. Ensure all dependencies are installed correctly
3. Verify your data format matches requirements
4. Check Python and package versions

## 🐳 Docker Configuration Details

### Container Architecture

- **Base Image**: Python 3.11-slim for optimal size and security
- **Security**: Runs as non-root user (`appuser`)
- **Health Checks**: Built-in health monitoring for Streamlit
- **Multi-stage**: Optimized for production deployment

### Volume Mounts

- `/app/data` - Mount your earthquake data files
- `/app/outputs` - Generated visualizations and reports
- `/app/src` - Source code (for development mode)

### Environment Variables

- `STREAMLIT_PORT` - Dashboard port (default: 8501)
- `STREAMLIT_HOST` - Dashboard host (default: 0.0.0.0)
- `PYTHONPATH` - Python module path
- `DEBUG` - Enable debug mode

### Container Modes

- `dashboard` - Streamlit web interface (default)
- `analysis` - Batch processing mode
- `shell` - Interactive development
- `test` - Run module tests

## 🎯 Next Steps

- **Add Machine Learning**: Implement earthquake prediction models
- **Enhanced Geography**: Add country/region boundary analysis
- **Real-time Data**: Connect to live earthquake feeds
- **Advanced Statistics**: Add more sophisticated statistical tests
- **Export Features**: Add PDF report generation
- **Database Integration**: Support for database connections
- **Kubernetes Deployment**: Add K8s manifests for scaling
- **CI/CD Pipeline**: Automated testing and deployment

---

**Built with**: Python, Streamlit, Plotly, Folium, Pandas, Scikit-learn, Matplotlib, Seaborn, Docker

**Author**: Earthquake Risk Analysis Team
**Version**: 1.0.0
**Last Updated**: October 2025
