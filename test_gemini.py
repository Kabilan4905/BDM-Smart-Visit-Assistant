import tomllib
import time
from google import genai

# Read API key
with open(".streamlit/secrets.toml", "rb") as file:
    secrets = tomllib.load(file)

client = genai.Client(
    api_key=secrets["GEMINI_API_KEY"]
)

# Retry mechanism
for attempt in range(3):

    try:
        print(f"Attempt {attempt + 1}...")

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents="Explain the role of a BDM in two sentences."
        )

        print("\nGemini API Connected Successfully!")
        print(response.text)
        break

    except Exception as e:

        print("Error:", e)

        if "503" in str(e) and attempt < 2:
            wait_time = 2 ** (attempt + 1)
            print(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

        else:
            print("Gemini API is currently unavailable.")