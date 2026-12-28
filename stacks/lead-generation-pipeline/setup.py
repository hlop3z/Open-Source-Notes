# /// script
# requires-python = ">=3.11"
# ///
"""Create .env with new secrets, and your settings in leads/. Usage: uv run setup.py"""

import re
import secrets
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    env = HERE / ".env"
    if not env.exists():
        text = (HERE / ".env.example").read_text(encoding="utf-8")
        text = re.sub(r"^(DB_PASSWORD|ENCRYPTION_KEY)=$", lambda m: f"{m[1]}={secrets.token_hex(32)}", text, flags=re.MULTILINE)
        env.write_text(text, encoding="utf-8", newline="\n")
    (HERE / "leads").mkdir(exist_ok=True)
    for source, target in (("example.toml", "leads.toml"), ("example-guide.md", "guide.md")):
        if not (HERE / "leads" / target).exists():
            shutil.copy(HERE / source, HERE / "leads" / target)
    print("Ready. Now edit leads/leads.toml and leads/guide.md.")


if __name__ == "__main__":
    main()
