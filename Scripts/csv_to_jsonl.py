import pandas as pd
import os
from pathlib import Path


def convert_xlsx_to_jsonl(input_file, output_file):
    """
    Converts an Excel file to a JSONL file, preserving all columns
    shown in the screenshot (id, Subset, Norm, Prompt, CoT, Answer, etc.).
    """

    # Check if file exists
    if not os.path.exists(input_file):
        print(f"Error: The file '{input_file}' was not found.")
        return

    print(f"Reading {input_file}...")

    try:
        # Read the Excel file
        # dtype=str ensures IDs (like 10000-a) are kept as strings, not converted to numbers
        df = pd.read_excel(input_file, dtype=str)

        # (Optional) Clean column names if necessary.
        # This strips whitespace from headers to ensure clean keys.
        df.columns = df.columns.str.strip()

        print(f"Detected columns: {list(df.columns)}")

        # Write to JSONL
        # orient='records' creates a list of dictionaries
        # lines=True puts each dictionary on a new line (JSONL format)
        # force_ascii=False ensures non-English characters are preserved
        df.to_json(output_file, orient='records', lines=True, force_ascii=False)

        print(f"Success! Converted to {output_file}")

    except Exception as e:
        print(f"An error occurred: {e}")


# --- CONFIGURATION ---
script_path = Path(__file__).resolve().parent
input_filename = script_path.parent/'Datasets_csv'/'Dataset_M300_Qwen_xlsx.xlsx' # Change this to your actual Excel filename
output_filename = '../Datasets_jsonl/Dataset_M300_Qwen.jsonl'

if __name__ == "__main__":

    convert_xlsx_to_jsonl(input_filename, output_filename)