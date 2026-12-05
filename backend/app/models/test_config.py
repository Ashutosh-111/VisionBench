
import os
from dotenv import load_dotenv

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")
openai_key = os.getenv("OPENAI_API_KEY")

gemini_model = os.getenv("GEMINI_MODEL")
openai_model = os.getenv("OPENAI_MODEL")

print("Gemini API key loaded:", bool(gemini_key))
print("OpenAI API key loaded:", bool(openai_key))

print("Gemini model:", gemini_model)
print("OpenAI model:", openai_model)
