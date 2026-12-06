import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path
import requests

URL = "https://api.bybit.com/v5/market/tickers"
LOG_FILE = Path("alerts_log.json")


def get_price(symbol: str) -> float | None:
    try:
        response = requests.get(
            URL,
            params={"category": "spot", "symbol": symbol},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()

        if data.get("retCode") != 0 or not data["result"]["list"]:
            print(f"Invalid symbol or API error: {data.get('retMsg')}")
            return None

        return float(data["result"]["list"][0]["lastPrice"])

    except requests.RequestException as e:
        print(f"Network error: {e}")
        return None


def log_alert(symbol: str, target_price: float, hit_price: float) -> None:
    entry = {
        "symbol": symbol,
        "target_price": target_price,
        "hit_price": hit_price,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }

    history = []
    if LOG_FILE.exists():
        try:
            history = json.loads(LOG_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            history = []

    history.append(entry)
    LOG_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Live Bybit Spot Price Watcher")
    parser.add_argument("--symbol", required=True, help="Trading pair (e.g., BTCUSDT)")
    parser.add_argument("--target", required=True, type=float, help="Target alert price")
    parser.add_argument("--interval", type=int, default=5, help="Polling interval in seconds (default: 5)")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    symbol = args.symbol.upper().strip()
    target_price = args.target

    initial_price = get_price(symbol)
    if initial_price is None:
        print("Could not fetch starting price. Exiting.")
        sys.exit(1)

    alert_above = target_price > initial_price
    direction = "above" if alert_above else "below"
    print(f"Watching {symbol} (Current: ${initial_price}) | Alerting when {direction} ${target_price}...\n")

    while True:
        current_price = get_price(symbol)

        if current_price is not None:
            now = datetime.now().strftime("%H:%M:%S")
            print(f"[{now}] {symbol}: ${current_price}")

            hit = (alert_above and current_price >= target_price) or (
                not alert_above and current_price <= target_price
            )

            if hit:
                print(f"\n\aALERT! {symbol} hit ${current_price} (Target: ${target_price})")
                log_alert(symbol, target_price, current_price)
                print(f"Saved alert to {LOG_FILE}")
                break

        time.sleep(args.interval)


if __name__ == "__main__":
    main()