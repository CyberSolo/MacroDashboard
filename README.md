# Five Charts Macro Dashboard

A professional-grade Python dashboard that tracks macro-economic indicators to determine the current risk environment (Risk-On / Neutral / Risk-Off).

## Features

- **US 10Y Treasury Yield**: Tracks trend (Up/Down/Flat).
- **US 10Y Real Yield**: Tracks Real Yield (Nominal - Breakeven) levels and trend.
- **US Dollar Index (DXY)**: Tracks DXY strength/weakness.
- **NASDAQ 100**: Acts as a risk proxy, analyzing trend and relative strength vs SPX.
- **BTC vs NASDAQ**: Analyzes Bitcoin's relative strength against Tech stocks.

## Prerequisites

- Python 3.9+
- Internet connection (fetches data from Yahoo Finance and FRED)

## Setup

This project uses a `Makefile` for easy management.

1. **Initialize the environment**:
   ```bash
   make setup
   ```
   This will create a virtual environment (`venv`), upgrade pip, and install all dependencies from `requirements.txt`.

## Usage

**Run the dashboard**:
```bash
make run
```

This will execute the main script using the isolated virtual environment. It outputs a JSON object with the current status of each chart and the aggregated Macro Environment score.

Example Output:
```json
{
  "us10y_trend": "flat",
  "real_rate_state": "neutral",
  "dxy_state": "range",
  "equity_risk": "bull",
  "btc_relative": "underperform",
  "macro_score": 0,
  "macro_env": "NEUTRAL"
}
```

## Development

- **Clean up**:
  ```bash
  make clean
  ```
  Removes the virtual environment and cached files.

## Project Structure

- `main.py`: Entry point. Orchestrates data fetching and analysis.
- `data.py`: Handles data fetching from APIs (Yahoo Finance, FRED).
- `analysis.py`: Core logic for technical indicators and scoring.
- `requirements.txt`: Python dependencies.
- `Makefile`: Automation for setup and execution.

## Methodology

The dashboard aggregates signals from 5 charts. Each chart contributes a score (-2 to +2).
- **RISK_ON**: Score ≥ +3
- **WEAK_RISK_ON**: Score +1 to +2
- **NEUTRAL**: Score 0 to -1
- **RISK_OFF**: Score ≤ -2
