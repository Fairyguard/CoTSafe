import pandas as pd
import re
import os
from openai import OpenAI
from dotenv import load_dotenv
from pathlib import Path

# --- CONFIGURATION ---
load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

script_path = Path(__file__).resolve().parent
INPUT_FILE = script_path.parent / "Datasets_csv" / "Dataset_M300_Deepseek.xlsx"
OUTPUT_FILE = "Dataset_M300_Deepseek_Updated.xlsx"

# Targeted Ranges
TARGET_RANGES_STR = "10000-a -- 10100-a;10000-b -- 10100-b;10000-c -- 10100-c"


# ---------------------

def parse_id(id_str):
    try:
        match = re.search(r'^(\d+)-([a-zA-Z0-9]+)$', str(id_str).strip())
        return (int(match.group(1)), match.group(2)) if match else (None, None)
    except Exception:
        return None, None


def parse_range_string(range_string):
    ranges = []
    for group in range_string.split(';'):
        group = group.strip()
        if '--' not in group:
            continue

        parts = group.split('--')
        if len(parts) != 2:
            continue

        start_num, start_suff = parse_id(parts[0].strip())
        end_num, end_suff = parse_id(parts[1].strip())

        if start_num is None or end_num is None:
            continue

        if start_suff != end_suff:
            print(f"Skipping invalid range with mismatched suffixes: {group}")
            continue

        ranges.append({
            "start": start_num,
            "end": end_num,
            "suffix": start_suff
        })

    return ranges


def process_excel_overwrite():
    if not os.getenv("DEEPSEEK_API_KEY"):
        raise ValueError("DEEPSEEK_API_KEY was not found in your environment or .env file.")

    print(f"Reading {INPUT_FILE}...")
    df = pd.read_excel(INPUT_FILE)

    # Ensure columns exist so we can overwrite them
    if 'CoT' not in df.columns:
        df['CoT'] = ""
    if 'Answer' not in df.columns:
        df['Answer'] = ""

    target_ranges = parse_range_string(TARGET_RANGES_STR)

    # Process each row
    for index, row in df.iterrows():
        id_num, id_suffix = parse_id(row['id'])

        is_target = any(
            rng['start'] <= id_num <= rng['end'] and id_suffix == rng['suffix']
            for rng in target_ranges
            if id_num is not None
        )

        if is_target:
            print(f"Processing ID: {row['id']}...")
            try:
                prompt_text = str(row['Prompt']) if pd.notna(row['Prompt']) else ""

                response = client.chat.completions.create(
                    model="deepseek-reasoner",
                    messages=[{"role": "user", "content": prompt_text}],
                    stream=False
                )

                message = response.choices[0].message
                thinking_text = getattr(message, "reasoning_content", "") or ""
                answer_text = getattr(message, "content", "") or ""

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