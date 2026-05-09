from datetime import datetime
from pathlib import Path


class BotLogger:
    def __init__(self, logfile: str) -> None:
        self.path = Path(logfile)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def write(self, message: str) -> None:
        stamp = datetime.utcnow().isoformat()
        with self.path.open("a", encoding="utf-8") as f:
            f.write(f"[{stamp}] {message}\n")
