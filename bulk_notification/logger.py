
from pathlib import Path
from datetime import datetime
Path("logs").mkdir(exist_ok=True)
def log(name,msg):
    with open(Path("logs")/name,"a",encoding="utf8") as f:
        f.write(f"{datetime.now()} | {msg}\n")
