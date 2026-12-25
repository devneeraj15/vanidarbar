"""One small Sarvam chat call, to check that the key and SDK work."""
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv(Path(__file__).parent / ".env")
if not os.environ.get("SARVAM_API_KEY"):
    sys.exit("Set SARVAM_API_KEY in backend/.env first.")
sys.stdout.reconfigure(encoding="utf-8")  # Windows consoles may not default to UTF-8

response = SarvamAI(api_subscription_key=os.environ["SARVAM_API_KEY"]).chat.completions_v2(
    model="sarvam-105b",
    messages=[{"role": "user", "content": "Write one rhyming Hindi doha about Monday meetings. Reply with the doha only."}],
    max_tokens=4096,
)
print(response.choices[0].message.content)
