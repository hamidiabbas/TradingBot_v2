"""Setup script for TradingBot_v2"""

from setuptools import setup, find_packages

setup(
    name="tradingbot-v2",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.20.0",
        "pandas>=1.3.0",
        "MetaTrader5>=5.0.0",
        "scikit-learn>=1.0.0",
        "PyYAML>=5.4.0",
        "SQLAlchemy>=2.0.0",
        "alembic>=1.7.0",
        "requests>=2.26.0",
        "python-dotenv>=0.19.0",
        "cryptography>=3.4.0",
    ],
    extras_require={
        "ml": [
            "torch>=2.0.0",
            "tensorflow>=2.10.0",
            "xgboost>=1.6.0",
        ],
        "redis": ["redis>=4.0.0"],
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "isort>=5.10.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
    },
    python_requires=">=3.10",
    author="Trading Bot Contributors",
    description="Advanced trading bot with ML integration and multi-layer risk management",
    long_description_content_type="text/markdown",
)
