from openai import OpenAI
from config import get_api_key

apikey = get_api_key()

if not apikey:
    raise SystemExit("OPENAI_API_KEY is not set. Set it, then run this script again.")

client = OpenAI(api_key=apikey)

print(response)
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Write an email to my boss for resignation?"}],
    temperature=0.7,
    max_tokens=256,
)
