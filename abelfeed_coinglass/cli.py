from __future__ import annotations

import argparse
import json

from .client import CoinGlassClient


def main() -> None:
    p = argparse.ArgumentParser(description="Fetch CoinGlass derivatives & ETF data via Abelfeed API.")
    p.add_argument(
        "--dataset",
        default="futures_markets",
        help="futures_markets, funding_rates, open_interest, liquidations, long_short_ratio, spot_rsi, btc_etf_list, btc_etf_history, btc_etf_inflows, global_stats",
    )
    p.add_argument("--symbols", default="BTC,ETH", help="Comma-separated symbols (e.g. BTC,ETH,SOL)")
    p.add_argument("--time-type", type=int, default=1)
    p.add_argument("--max-results", type=int, default=20)
    args = p.parse_args()

    client = CoinGlassClient()
    rows = client.fetch(
        dataset=args.dataset,
        symbols=[s.strip().upper() for s in args.symbols.split(",") if s.strip()],
        time_type=args.time_type,
        max_results=args.max_results,
    )
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
