import os

API_KEY = os.getenv("COINDCX_API_KEY", "")
API_SECRET = os.getenv("COINDCX_API_SECRET", "")
SYMBOLS = ["ZEC/USDT"]
TIMEFRAME = "5m"
LEVERAGE = 10
MAX_ACCOUNT_RISK = 0.8
MAX_SPREAD_PCT = 0.2
POSITION_SIZE_USDT = 100
POLL_SECONDS = 30
DATA_DIR = "coindcx_bot/data"
LOG_FILE = "coindcx_bot/trade_log.txt"
