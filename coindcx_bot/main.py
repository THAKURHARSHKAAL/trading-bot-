import time
from pathlib import Path

from .config import DATA_DIR, LOG_FILE, POLL_SECONDS, SYMBOLS, TIMEFRAME
from .exchange_helper import ExchangeHelper
from .logger import BotLogger
from .strategy import analyze_signals


def save_snapshot(symbol: str, df) -> None:
    safe_symbol = symbol.replace("/", "_")
    path = Path(DATA_DIR) / f"{safe_symbol}_{TIMEFRAME}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)


def run() -> None:
    logger = BotLogger(LOG_FILE)
    exchange = ExchangeHelper()

    logger.write("Bot started")
    while True:
        for symbol in SYMBOLS:
            try:
                if not exchange.allowed_to_trade(symbol):
                    logger.write(f"Skip {symbol}: spread > 0.2%")
                    continue

                df = exchange.fetch_ohlcv_df(symbol=symbol, timeframe=TIMEFRAME)
                save_snapshot(symbol=symbol, df=df)
                action = analyze_signals(df)
                last_price = float(df.iloc[-1]["close"])

                if action in {"buy", "sell"}:
                    balance = exchange.exchange.fetch_balance()
                    free_usdt = float(balance["free"].get("USDT", 0))
                    order = exchange.place_leveraged_order(
                        symbol=symbol,
                        side=action,
                        entry_price=last_price,
                        free_usdt=free_usdt,
                    )
                    logger.write(f"{symbol} {action.upper()} @ {last_price} | order={order}")
                else:
                    logger.write(f"{symbol} HOLD @ {last_price}")

            except Exception as exc:
                logger.write(f"Error on {symbol}: {exc}")

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    run()
