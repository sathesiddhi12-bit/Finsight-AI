import os
from dotenv import load_dotenv

load_dotenv()

# --- 1. Define Paths Robustly ---
# Get the absolute path of the file 'config.py'
CURRENT_FILE_PATH = os.path.abspath(__file__)
# Go up one level to get the 'core' folder
CORE_DIR = os.path.dirname(CURRENT_FILE_PATH)
# Define prompts directory
PROMPTS_DIR = os.path.join(CORE_DIR, 'prompts')

print(f"DEBUG: Looking for prompts in: {PROMPTS_DIR}") # <--- Check your terminal for this!

def load_prompt_file(filename):
    """Helper to read text files safely."""
    file_path = os.path.join(PROMPTS_DIR, filename)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        # RETURN THE ERROR SO THE AI SEES IT
        print(f"CRITICAL ERROR: Could not find {filename} at {file_path}")
        return f"SYSTEM ERROR: The schema file was not found at {file_path}. Please contact the admin."

# --- 2. Define the Config Class ---
class Config:
    # API KEYS
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

    # MODELS

    # You can change this to any OpenRouter model string anytime
    MODEL_NAME = os.getenv("MODEL_NAME", "qwen/qwen3-coder:free")

    # --- OPTION: Google Gemini 2.0 Flash (Fastest & Smartest Free Model) ---
    # MODEL_NAME=os.getenv("MODEL_NAME", "google/gemini-2.0-flash-exp:free")

    # PROMPTS
    # This will now contain the actual text or a clear error message
    PROMPT_SQL_SCHEMA = load_prompt_file('schema_context.txt')
    PROMPT_SUMMARY_TEMPLATE = load_prompt_file('summary_context.txt')