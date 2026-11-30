from __future__ import annotations

import os
from typing import Any

from apify_client import ApifyClient

ACTOR_ID = "abelfeed/coinglass-derivatives-fast-api"


class CoinGlassClient:
    """Thin Python wrapper around the Abelfeed CoinGlass Derivatives Fast API Actor."""

    def __init__(self, api_token: str | None = None) -> None:
        token = api_token or os.getenv("APIFY_TOKEN")
        if not token:
            raise ValueError(
                "Missing APIFY_TOKEN. Create a free Apify account ($5/mo free credits) "
                "at https://apify.com/abelfeed/coinglass-derivatives-fast-api"
            )
        self._client = ApifyClient(token)

    def fetch(
        self,
        dataset: str = "futures_markets",
        symbols: list[str] | None = None,
        time_type: int = 1,
        max_results: int = 50,
    ) -> list[dict[str, Any]]:
        run_input: dict[str, Any] = {
            "dataset": dataset,
            "symbols": symbols or ["BTC", "ETH"],
            "timeType": time_type,
            "maxResults": max_results,
        }
        run = self._client.actor(ACTOR_ID).call(run_input=run_input)
        return list(self._client.dataset(run["defaultDatasetId"]).iterate_items())
