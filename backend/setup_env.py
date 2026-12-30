"""Create development configuration without overwriting existing secrets."""
import secrets
from pathlib import Path

root = Path(__file__).resolve().parent
template = (root / ".env.example").read_text(encoding="utf-8-sig")
with (root / ".env").open("x", encoding="utf-8") as output:
    for line in template.splitlines():
        key = line.partition("=")[0]
        if key in {"SECRET_KEY", "JWT_SECRET_KEY", "DB_PASSWORD"}:
            line = key + "=" + secrets.token_hex(40)
        print(line, file=output)
