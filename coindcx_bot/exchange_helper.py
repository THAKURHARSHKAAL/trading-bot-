from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List

import ccxt
import pandas as pd

from .config import (
    API_KEY,
    API_SECRET,
    LEVERAGE,
    MAX_ACCOUNT_RISK,
    MAX_SPREAD_PCT,
    POSITION_SIZE_USDT,
)


@dataclass
class OrderTargets:
    stop_loss_price: float
    take_profit_price: float


class ExchangeHelper:
    def __init__(self) -> None:
        self.exchange = ccxt.coindcx({"apiKey": API_KEY, "secret": API_SECRET, "enableRateLimit": True})

    def fetch_ohlcv_df(self, symbol: str, timeframe: str, limit: int = 120) -> pd.DataFrame:
        rows: List[List[float]] = self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
        df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume"])
        return df

    def fetch_spread_pct(self, symbol: str) -> float:
        book: Dict[str, Any] = self.exchange.fetch_order_book(symbol)
        best_bid = book["bids"][0][0]
        best_ask = book["asks"][0][0]
        mid = (best_bid + best_ask) / 2
        return ((best_ask - best_bid) / mid) * 100

    def allowed_to_trade(self, symbol: str) -> bool:
        return self.fetch_spread_pct(symbol) <= MAX_SPREAD_PCT

    def compute_order_targets(self, side: str, entry_price: float) -> OrderTargets:
        stop_loss_price = entry_price * (0.99 if side == "buy" else 1.01)
        take_profit_price = entry_price * (1.03 if side == "buy" else 0.97)
        return OrderTargets(stop_loss_price=stop_loss_price, take_profit_price=take_profit_price)

    def calc_position_size(self, free_usdt: float, entry_price: float) -> float:
        risked_capital = free_usdt * MAX_ACCOUNT_RISK
        notional = min(risked_capital * LEVERAGE, POSITION_SIZE_USDT * LEVERAGE)
        return notional / entry_price

    def place_leveraged_order(self, symbol: str, side: str, entry_price: float, free_usdt: float) -> dict:
        amount = self.calc_position_size(free_usdt=free_usdt, entry_price=entry_price)
        targets = self.compute_order_targets(side=side, entry_price=entry_price)

        return self.exchange.create_order(
            symbol=symbol,
            type="market",
            side=side,
            amount=amount,
            params={
                "leverage": LEVERAGE,
                "stopLossPrice": targets.stop_loss_price,
                "takeProfitPrice": targets.take_profit_price,
            },
        )
