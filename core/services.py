import requests
import json
import re
import logging
from .config import Config

logger = logging.getLogger(__name__)

def call_openrouter(prompt, temperature=0.1):
    """
    Generic API handler. Uses the model defined in Config.
    """
    headers = {
        "Authorization": f"Bearer {Config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",
        "X-Title": "Banking AI Assistant"
    }
    
    payload = {
        "model": Config.MODEL_NAME, 
        "messages": [{"role": "user", "content": prompt}],
        "temperature": temperature,
    }

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            data=json.dumps(payload),
            timeout=30
        )
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
        
    except Exception as e:
        logger.error(f"OpenRouter API Failure: {str(e)}")
        return "Error: AI Service Unavailable"

def get_sql_from_llm(user_question):
    # 1. Combine Schema (from txt file) + Question
    full_prompt = f"{Config.PROMPT_SQL_SCHEMA}\n\nUser Question: {user_question}\nSQL Query:"
    
    logger.info(f"Generating SQL using {Config.MODEL_NAME}")
    generated_text = call_openrouter(full_prompt, temperature=0.1)
    
    if generated_text.startswith("Error"):
        return generated_text

    sql_query = clean_sql(generated_text)
    
    if not is_safe_sql(sql_query):
        logger.warning(f"Blocked unsafe SQL: {sql_query}")
        return "ERROR: Unsafe query detected."
        
    return sql_query

def summarize_results(question, results, columns):
    # Limit data to save tokens
    data_preview = [dict(zip(columns, row)) for row in results[:5]]
    
    # 2. Fill the Template (from txt file)
    # The .format() method replaces {user_question} and {data_preview} in the text file
    try:
        prompt = Config.PROMPT_SUMMARY_TEMPLATE.format(
            user_question=question,
            data_preview=data_preview
        )
        
        return call_openrouter(prompt, temperature=0.3)
    except Exception as e:
        logger.error(f"Prompt formatting failed: {e}")
        return "Error generating summary prompt."

def clean_sql(text):
    text = re.sub(r'```sql', '', text, flags=re.IGNORECASE)
    text = text.replace("```", "").strip()
    return text

def is_safe_sql(sql):
    forbidden = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'TRUNCATE', 'GRANT']
    upper_sql = sql.upper()
    for word in forbidden:
        if re.search(r'\b' + word + r'\b', upper_sql):
            return False
    return True