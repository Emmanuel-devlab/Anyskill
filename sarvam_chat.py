import os
from pathlib import Path

from sarvamai import SarvamAI


for line in Path(".env").read_text().splitlines():
    if line.startswith("SARVAM_API_KEY="):
        os.environ.setdefault("SARVAM_API_KEY", line.split("=", 1)[1].strip())
        break

api_key = os.getenv("SARVAM_API_KEY")
if not api_key:
    raise SystemExit("Paste your Sarvam API key into .env first.")

client = SarvamAI(api_subscription_key=api_key)
response = client.chat.completions(
    messages=[{"role": "user", "content": "Say hello in one sentence."}],
    model="sarvam-105b-conversations",
)

print(response.choices[0].message.content)
