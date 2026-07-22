# Live Geopolitical Oil Price Impact Explorer

## Overview
An interactive web dashboard that explores how geopolitical events impact 
oil prices in real time. Select a major geopolitical event and see how WTI 
and Brent crude prices moved 30 days before and after. Includes live oil 
prices and real-time energy news headlines.

## Features
- Geopolitical event dropdown — select from major market events and see price impact
- Interactive before/after price chart with event annotation
- Stats panel — price change %, volatility spike, spread widening
- Live energy news headlines powered by NewsAPI
- Live current WTI and Brent prices updated in real time

## Tech Stack
- Python
- Streamlit — web app framework
- Plotly — interactive charts
- SQLite — events database
- yfinance — live and historical price data
- NewsAPI — live energy headlines

## How to run locally
```bash
pip install streamlit plotly yfinance requests
streamlit run app.py
```

## Live Demo
Coming soon — will be deployed on Streamlit Cloud

## Status
In progress
