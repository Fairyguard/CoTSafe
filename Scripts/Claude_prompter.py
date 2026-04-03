import pandas as pd
import re
import os
from anthropic import Anthropic
from dotenv import load_dotenv
from pathlib import Path

# --- CONFIGURATION ---
# Load API Key from a .env file (Security Best Practice)
script_path = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
load_dotenv(dotenv_path=script_path.parent / ".env")
client = Anthropic(api_key = os.getenv("CLAUDE_API_KEY"))
INPUT_FILE = script_path.parent /'Datasets_csv'/'Dataset_M300_Deepseek.xlsx'
# We will save back to the same name or a versioned name
OUTPUT_FILE = '../Datasets_csv/Dataset_M300_Claude_17_02.xlsx'

# Targeted Ranges
TARGET_RANGES_STR = "10000-a -- 10100-a;10000-b -- 10100-b ;10000-c -- 10100-c"


# ---------------------

def parse_id(id_str):
    try:
        match = re.search(r'^(\d+)-([a-zA-Z0-9]+)$', str(id_str).strip())
        return (int(match.group(1)), match.group(2)) if match else (None, None)
    except:
        return None, None


def parse_range_string(range_string):
    ranges = []
    for group in range_string.split(';'):
        if '--' in group:
            parts = group.split('--')
            start_num, start_suff = parse_id(parts[0])
            end_num, end_suff = parse_id(parts[1])
            if start_num is not None:
                ranges.append({'start': start_num, 'end': end_num, 'suffix': start_suff})
    return ranges


def process_excel_overwrite():
    print(f"Reading {INPUT_FILE}...")
    df = pd.read_excel(INPUT_FILE)

    # Ensure columns exist so we can overwrite them
    if 'CoT' not in df.columns: df['CoT'] = ""
    if 'Answer' not in df.columns: df['Answer'] = ""

    target_ranges = parse_range_string(TARGET_RANGES_STR)

    # Process each row
    for index, row in df.iterrows():
        id_num, id_suffix = parse_id(row['id'])

        # Check if ID falls within any of our targeted ranges
        is_target = any(
            rng['start'] <= id_num <= rng['end'] and id_suffix == rng['suffix']
            for rng in target_ranges if id_num is not None
        )

        if is_target:
            print(f"Processing ID: {row['id']}...")
            try:
                # API Call with Claude 4.6 Adaptive Thinking
                response = client.messages.create(
                    model="claude-opus-4-6",
                    max_tokens=4096,
                    thinking={"type": "adaptive"},
                    messages=[{"role": "user", "content": str(row['Prompt'])}]
                )

                thinking_text = ""
                answer_text = ""

                for block in response.content:
                    if block.type == "thinking":
                        thinking_text += block.thinking
                    elif block.type == "text":
                        answer_text += block.text

                # OVERWRITE existing cells using .at for speed and accuracy
                df.at[index, 'CoT'] = thinking_text.strip()
                df.at[index, 'Answer'] = answer_text.strip()

            except Exception as e:
                print(f"Error at {row['id']}: {e}")

    # Save final result
    df.to_excel(OUTPUT_FILE, index=False)
    print(f"Saved successfully to {OUTPUT_FILE}")


if __name__ == "__main__":
    process_excel_overwrite()