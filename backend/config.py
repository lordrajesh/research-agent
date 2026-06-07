from dotenv import load_dotenv
import os

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "llama-3.3-70b-versatile"

MAX_LOOPS = 3          # prevent infinite research loops
RESULTS_PER_SEARCH = 3 # web results per search
REPORTS_PATH = "./data/reports"