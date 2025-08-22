"""
Setup script for EcoPulse Dashboard
For local development and deployment
"""

from setuptools import setup, find_packages

# Read README for long description
try:
    with open("README.md", "r", encoding="utf-8") as fh:
        long_description = fh.read()
except FileNotFoundError:
    long_description = "EcoPulse - Live Air Quality Monitoring Dashboard"

setup(
    name="ecopulse-dashboard",
    version="2.0.0",
    author="EcoPulse Team",
    description="Live Air Quality Monitoring Dashboard with Real-time Updates",
    long_description=long_description,
    long_description_content_type="text/markdown",
    
    # Package information
    packages=find_packages(),
    include_package_data=True,
    
    # Dependencies
    install_requires=[
        "streamlit>=1.48.0",
        "pandas>=2.0.0", 
        "numpy>=1.24.0",
        "plotly>=5.15.0",
    ],
    
    # Optional dependencies for development
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
        ]
    },
    
    # Entry points
    entry_points={
        "console_scripts": [
            "ecopulse=main:main",
        ],
    },
    
    # Classifiers
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering :: Atmospheric Science",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    
    # Minimum Python version
    python_requires=">=3.8",
    
    # Project URLs
    project_urls={
        "Documentation": "https://github.com/ecopulse/dashboard",
        "Source": "https://github.com/ecopulse/dashboard",
        "Tracker": "https://github.com/ecopulse/dashboard/issues",
    },
)