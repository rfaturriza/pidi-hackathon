"""
OJK Sharia Stock List Validator
Validates stocks against OJK Sharia indices: JII, JII70, and ISSI.

Index Priority: JII > JII70 > ISSI
  - JII:   Jakarta Islamic Index (30 most liquid Sharia stocks)
  - JII70: Jakarta Islamic Index 70 (70 most liquid Sharia stocks)
  - ISSI:  Indeks Saham Syariah Indonesia (all OJK-approved Sharia stocks)
"""

import json
from typing import Dict, Optional, List
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class OJKValidator:
    """Validates stocks against OJK Sharia index lists (ISSI, JII, JII70)."""

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent / "data"
        else:
            data_dir = Path(data_dir)

        self.data_dir = data_dir
        self.issi_stocks: Dict[str, Dict] = {}
        self._load_issi_list()

    def _load_issi_list(self):
        """Load ISSI / JII / JII70 list from the JSON file."""
        path = self.data_dir / "ojk_issi_list.json"
        try:
            if path.exists():
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for stock in data.get("stocks", []):
                        ticker = stock.get("ticker", "").upper()
                        if ticker:
                            self.issi_stocks[ticker] = stock
            else:
                logger.warning(f"ISSI list not found at {path}")
        except Exception as e:
            logger.error(f"Error loading ISSI list: {e}")

    # ------------------------------------------------------------------
    # Public helpers
    # ------------------------------------------------------------------

    def validate(self, ticker: str) -> Dict:
        """
        Validate whether a stock is in OJK Sharia lists.

        Returns dict with:
            is_listed: True | False | None (if data unavailable)
            indices:   list of indices the stock belongs to (e.g. ["ISSI", "JII70"])
            highest_index: the highest-priority index or None
            message: human-readable message
            details: raw stock record
        """
        ticker = ticker.upper().replace(".JK", "").strip()

        if not self.issi_stocks:
            return {
                "is_listed": None,
                "ticker": ticker,
                "indices": [],
                "highest_index": None,
                "message": "OJK Sharia stock list not available",
                "details": None,
            }

        stock = self.issi_stocks.get(ticker)
        if not stock:
            return {
                "is_listed": False,
                "ticker": ticker,
                "indices": [],
                "highest_index": None,
                "message": "Stock is NOT listed in any OJK Sharia index (ISSI/JII70/JII)",
                "details": None,
            }

        # Determine indices
        indices: List[str] = []
        if stock.get("issi", False):
            indices.append("ISSI")
        if stock.get("jii70", False):
            indices.append("JII70")
        if stock.get("jii", False):
            indices.append("JII")

        # If the old format has no boolean flags, assume at least ISSI
        if not indices:
            indices.append("ISSI")

        # Highest priority
        priority_order = ["JII", "JII70", "ISSI"]
        highest = next((idx for idx in priority_order if idx in indices), indices[0])

        idx_str = ", ".join(indices)
        return {
            "is_listed": True,
            "ticker": ticker,
            "indices": indices,
            "highest_index": highest,
            "message": f"Stock is listed in OJK Sharia index: {idx_str}",
            "details": stock,
        }

    def is_in_issi(self, ticker: str) -> Dict:
        """Alias — returns same shape as validate() for backward compat."""
        return self.validate(ticker)

    def get_issi_stock_info(self, ticker: str) -> Optional[Dict]:
        ticker = ticker.upper().replace(".JK", "").strip()
        return self.issi_stocks.get(ticker)

    def get_all_issi_stocks(self) -> List[Dict]:
        return list(self.issi_stocks.values())

    def get_issi_count(self) -> int:
        return len(self.issi_stocks)


# ----- Singleton -----
_validator_instance: Optional[OJKValidator] = None


def get_validator() -> OJKValidator:
    """Get singleton validator instance."""
    global _validator_instance
    if _validator_instance is None:
        _validator_instance = OJKValidator()
    return _validator_instance


def validate_issi(ticker: str) -> Dict:
    """Main function to validate if stock is in OJK Sharia list."""
    return get_validator().validate(ticker)


def get_issi_stocks() -> List[Dict]:
    """Get all OJK-listed Sharia stocks."""
    return get_validator().get_all_issi_stocks()
