# Bybit Spot Price Watcher CLI

A lightweight command-line tool that polls Bybit's v5 public spot market API at custom intervals, triggers a terminal alert when a target price is reached, and logs triggered alerts to JSON.

## Features
- Real-time spot price polling via Bybit public REST API (no API key required)
- Automatic upside/downside target detection
- CLI flag configuration via `argparse`
- Persistent alert history saved to `alerts_log.json`

## Setup

1. Clone the repository:
   git clone https://github.com/hassannoor-dev/price-watcher.git
   cd price-watcher

2. Create and activate a virtual environment:
   python -m venv venv
   venv\Scripts\activate

3. Install dependencies:
   pip install -r requirements.txt

## Usage

Run the watcher by passing `--symbol`, `--target`, and an optional `--interval` (in seconds):

python watcher.py --symbol BTCUSDT --target 96000 --interval 5

View all available options:
python watcher.py --help