from __future__ import annotations

import io
import json
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import MagicMock, patch

from abelfeed_coinglass import CoinGlassClient, __version__
from abelfeed_coinglass.cli import main as cli_main
from abelfeed_coinglass.client import ACTOR_ID


class TestCoinGlassClient(unittest.TestCase):
    def test_version_defined(self) -> None:
        self.assertTrue(__version__)

    def test_missing_token_raises(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                CoinGlassClient()

    @patch("abelfeed_coinglass.client.ApifyClient")
    def test_fetch_calls_actor_with_expected_payload(self, mock_apify_cls: MagicMock) -> None:
        mock_instance = mock_apify_cls.return_value
        mock_instance.actor.return_value.call.return_value = {"defaultDatasetId": "ds-123"}
        mock_instance.dataset.return_value.iterate_items.return_value = [
            {"dataset": "funding_rates", "symbol": "BTC", "rate": 0.0001}
        ]

        client = CoinGlassClient(api_token="test-token")
        rows = client.fetch(dataset="funding_rates", symbols=["BTC", "ETH"], time_type=2, max_results=25)

        mock_apify_cls.assert_called_once_with("test-token")
        mock_instance.actor.assert_called_once_with(ACTOR_ID)
        mock_instance.actor.return_value.call.assert_called_once_with(
            run_input={
                "dataset": "funding_rates",
                "symbols": ["BTC", "ETH"],
                "timeType": 2,
                "maxResults": 25,
            }
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["symbol"], "BTC")

    @patch("abelfeed_coinglass.cli.CoinGlassClient")
    def test_cli_outputs_valid_json(self, mock_client_cls: MagicMock) -> None:
        mock_client_cls.return_value.fetch.return_value = [{"symbol": "ETH", "openInterest": 1000}]
        argv = ["coinglass-fetch", "--dataset", "open_interest", "--symbols", "btc, eth", "--max-results", "10"]
        buf = io.StringIO()
        with patch.object(sys, "argv", argv), redirect_stdout(buf):
            cli_main()

        mock_client_cls.return_value.fetch.assert_called_once_with(
            dataset="open_interest",
            symbols=["BTC", "ETH"],
            time_type=1,
            max_results=10,
        )
        parsed = json.loads(buf.getvalue())
        self.assertEqual(parsed[0]["symbol"], "ETH")

    def test_server_json_manifest_valid(self) -> None:
        manifest = json.loads((Path(__file__).resolve().parents[1] / "server.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "io.github.abelfeed/coinglass-derivatives")
        self.assertEqual(
            manifest["remotes"][0]["url"],
            "https://mcp.apify.com/?tools=abelfeed/coinglass-derivatives-fast-api",
        )


if __name__ == "__main__":
    unittest.main()
