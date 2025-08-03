# Ad Campaign Analyzer

This project is a Streamlit-based interactive web application that allows users to upload and analyze ad campaign performance data. The tool supports data cleaning, visualization, and metric calculation to evaluate the effectiveness of marketing campaigns.

## Features

- Upload CSV files containing ad performance data
- Automated data cleaning and preprocessing
- Key metrics summary: total clicks, conversions, revenue
- Conversion rate trend analysis over time
- Derived metrics: CTR (%), CPC, CPA
- Top-N analysis by campaign name, device, location, or keyword
- Interactive plots and data tables

## Technologies Used

- Python 3.10+
- Streamlit
- Pandas
- Matplotlib
- NumPy

## File Structure
ad-campaign-analyzer/
├── ad_analyzer.py # Main Streamlit application
├── sample_data.csv # The sample dataset
├── Real Data.csv # Actual Dataset of the ad-campaigns.
├── requirements.txt # Python dependencies
└── README.md # Project documentation

## Getting Started

1. Clone the repository

2. Install dependencies
Create a virtual environment (optional but recommended), then install:

pip install -r requirements.txt

3. Run the Streamlit app

streamlit run app.py
Then open your browser to http://localhost:8501

## Sample Output
- Key metrics dashboard
- Conversion rate over time line chart
- Top-performing campaigns, locations, devices, or keywords
- Bar chart visualizations based on selected metric and grouping

