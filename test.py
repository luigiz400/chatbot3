import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

modelo = genai.GenerativeModel("gemini-1.5-flash")
resp = modelo.generate_content("Dime un saludo corto")
print(resp.text)
