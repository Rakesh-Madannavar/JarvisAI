import os

def _read_from_dotenv():
    dotenv_path = os.path.join(os.path.dirname(__file__), "OPENAI_API_KEY.env")
    if not os.path.exists(dotenv_path):
        return "OPENAI_API_KEY.env"

    try:
        with open(dotenv_path, "r", encoding="utf-8") as f:
            for raw_line in f:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                if key.strip() == "OPENAI_API_KEY":
                    return value.strip().strip('"').strip("'")
    except OSError:
        return ""

    return ""


def get_api_key():
    # Prefer process env var, then .env file.
    key = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")
    if key:
        return key
    return _read_from_dotenv()
