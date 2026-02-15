FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt requirements-ml.txt ./

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir -r requirements-ml.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs/trading logs/system logs/errors logs/audit \
    && mkdir -p data/historical data/cache \
    && mkdir -p state/snapshots \
    && mkdir -p results/backtest results/analytics

# Set Python path
ENV PYTHONPATH=/app:$PYTHONPATH

# Run the application
CMD ["python", "src/main.py"]
