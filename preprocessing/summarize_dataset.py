import pandas as pd
import openai
from tqdm import tqdm
import time
from dotenv import load_dotenv
import os

load_dotenv()

openai.api_key = os.getenv('OPENAI_API_KEY')

df = pd.read_csv('data/labeled_dataset.csv')

prompt_base = """Act as a technical analyst for Home Assistant. Read the following issue description and extract only the raw facts.

Reminder of the TIF Rule: A Thing Interaction Failure (TIF) ONLY occurs when two or more different resources/components conflict with or interfere with each other's behavior. If a component fails by itself, or if the problem is caused by user error or misconfiguration, it is NOT a TIF.

Answer ONLY using the structure below, filling in each field briefly and directly:

1. COMPONENTS: [List the systems/hardware involved]
2. SYMPTOM: [What failed?]
3. INTERACTION: [Does the failure involve a conflict between two different resources? Yes/No/Inconclusive. Explain why in one sentence.]

Issue:
"""

summaries = []

for text in tqdm(df['text_features_clean']):
    if not isinstance(text, str) or text.strip() == "":
        summaries.append("")
        continue
        
    try:
        response = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a software engineer focused on identifying interaction failures in IoT systems."},
                {"role": "user", "content": prompt_base + text[:3000]}
            ],
            temperature=0.2
        )
        summary = response.choices[0].message.content
        summaries.append(summary)
    except Exception as e:
        print(f"Error: {e}")
        summaries.append("API error")
    
    time.sleep(0.5)

df['text_summarized'] = summaries
df.to_csv('data/labeled_dataset.csv', index=False)