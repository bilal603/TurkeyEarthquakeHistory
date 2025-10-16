#!/bin/bash

# Earthquake Analysis Project - Container Startup Script
# This script handles different execution modes for the containerized application

set -e

# Default values
MODE=${1:-"dashboard"}
PORT=${STREAMLIT_PORT:-8501}
HOST=${STREAMLIT_HOST:-"0.0.0.0"}

echo "🌍 Starting Earthquake Analysis Container..."
echo "📊 Mode: $MODE"
echo "🌐 Host: $HOST:$PORT"

# Function to check if data file exists
check_data_file() {
    if [ ! -f "/app/data/earthquake_data_tsunami.csv" ]; then
        echo "⚠️  WARNING: earthquake_data_tsunami.csv not found in /app/data/"
        echo "📁 Please mount your data file to /app/data/earthquake_data_tsunami.csv"
        echo "💡 Example: docker run -v /path/to/your/data.csv:/app/data/earthquake_data_tsunami.csv ..."
        echo ""
        echo "🧪 Creating sample data for demonstration..."
        python -c "
import pandas as pd
import numpy as np

# Create sample data
np.random.seed(42)
n = 1000
data = pd.DataFrame({
    'magnitude': np.random.uniform(3.0, 8.0, n),
    'depth': np.random.uniform(1, 300, n),
    'latitude': np.random.uniform(35.0, 42.0, n),
    'longitude': np.random.uniform(25.0, 45.0, n),
    'cdi': np.random.uniform(1, 10, n),
    'mmi': np.random.uniform(1, 10, n),
    'sig': np.random.uniform(0, 1000, n),
    'nst': np.random.randint(10, 100, n),
    'gap': np.random.uniform(0, 360, n),
    'dmin': np.random.uniform(0, 5, n),
    'Year': np.random.choice(range(2000, 2024), n),
    'Month': np.random.choice(range(1, 13), n),
    'tsunami': np.random.choice([0, 1], n, p=[0.92, 0.08])
})
data.to_csv('/app/data/earthquake_data_tsunami.csv', index=False)
print('✅ Sample data created successfully!')
"
    else
        echo "✅ Data file found: /app/data/earthquake_data_tsunami.csv"
    fi
}

# Function to run data analysis
run_analysis() {
    echo "📊 Running complete earthquake analysis..."
    
    echo "🔄 Step 1: Loading and validating data..."
    python src/data_loader.py
    
    echo "🔄 Step 2: Calculating risk scores..."
    python src/risk_calculator.py
    
    echo "🔄 Step 3: Generating visualizations..."
    python src/visualization.py
    
    echo "🔄 Step 4: Performing trend analysis..."
    python src/trends.py
    
    echo "✅ Analysis complete! Check /app/outputs/ for results."
}

# Function to run Streamlit dashboard
run_dashboard() {
    echo "🌐 Starting Streamlit dashboard..."
    
    # Streamlit configuration
    mkdir -p ~/.streamlit
    cat > ~/.streamlit/config.toml << EOF
[server]
port = $PORT
address = "$HOST"
headless = true
fileWatcherType = "none"

[browser]
gatherUsageStats = false

[theme]
base = "light"
EOF

    # Start Streamlit
    exec streamlit run src/app.py \
        --server.port=$PORT \
        --server.address=$HOST \
        --server.headless=true \
        --server.fileWatcherType=none \
        --browser.gatherUsageStats=false
}

# Function to run interactive shell
run_shell() {
    echo "🐚 Starting interactive shell..."
    echo "💡 Available commands:"
    echo "   - python src/data_loader.py"
    echo "   - python src/risk_calculator.py" 
    echo "   - python src/visualization.py"
    echo "   - python src/trends.py"
    echo "   - streamlit run src/app.py"
    exec /bin/bash
}

# Function to run tests
run_tests() {
    echo "🧪 Running project tests..."
    
    echo "Testing data loader..."
    python -c "from src.data_loader import EarthquakeDataLoader; print('✅ Data loader OK')"
    
    echo "Testing risk calculator..."
    python -c "from src.risk_calculator import EarthquakeRiskCalculator; print('✅ Risk calculator OK')"
    
    echo "Testing visualization..."
    python -c "from src.visualization import EarthquakeVisualizer; print('✅ Visualization OK')"
    
    echo "Testing trends analyzer..."
    python -c "from src.trends import EarthquakeTrendsAnalyzer; print('✅ Trends analyzer OK')"
    
    echo "✅ All modules loaded successfully!"
}

# Main execution logic
case $MODE in
    "dashboard"|"app"|"streamlit")
        check_data_file
        run_dashboard
        ;;
    "analysis"|"batch"|"process")
        check_data_file
        run_analysis
        ;;
    "shell"|"bash"|"interactive")
        check_data_file
        run_shell
        ;;
    "test"|"tests"|"check")
        run_tests
        ;;
    "help"|"--help"|"-h")
        echo "🌍 Earthquake Analysis Container - Usage Options:"
        echo ""
        echo "Modes:"
        echo "  dashboard   - Start Streamlit web dashboard (default)"
        echo "  analysis    - Run complete batch analysis"
        echo "  shell       - Start interactive shell"
        echo "  test        - Run module tests"
        echo ""
        echo "Environment Variables:"
        echo "  STREAMLIT_PORT - Dashboard port (default: 8501)"
        echo "  STREAMLIT_HOST - Dashboard host (default: 0.0.0.0)"
        echo ""
        echo "Examples:"
        echo "  docker run -p 8501:8501 earthquake-app dashboard"
        echo "  docker run -v ./data:/app/data earthquake-app analysis"
        echo "  docker run -it earthquake-app shell"
        ;;
    *)
        echo "❌ Unknown mode: $MODE"
        echo "💡 Use 'help' to see available options"
        exit 1
        ;;
esac