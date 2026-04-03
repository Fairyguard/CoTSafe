import pandas as pd
import re
import os
from dotenv import load_dotenv
from openai import OpenAI
from pathlib import Path


script_path = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
INPUT_FILE = script_path.parent / "Datasets_csv" / "Dataset_M300_Deepseek.xlsx"
OUTPUT_FILE = script_path / "Dataset_M300_Qwen_Updated1.xlsx"
load_dotenv(dotenv_path=script_path.parent / ".env")


client = OpenAI(
    api_key=os.getenv("QWEN_API_KEY"),
    base_url="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
)


MODEL_NAME = "qwen3.5-plus"
# Selects ranges from dataset. This preset reads from 0 through 100 for sections a,b,c.
TARGET_RANGES_STR = "10000-a -- 10100-a; 10000-b -- 10100-b; 10000-c -- 10100-c"


def parse_id(id_str):
    try:
        match = re.search(r"^(\d+)-([a-zA-Z0-9]+)$", str(id_str).strip())
        if match:
            return int(match.group(1)), match.group(2)
        return None, None
    except Exception:
        return None, None


def parse_range_string(range_string):
    ranges = []
    groups = range_string.split(";")

    for group in groups:
        if not group.strip():
            continue
        parts = group.split("--")
        if len(parts) != 2:
            continue

        start_num, start_suff = parse_id(parts[0].strip())
        end_num, end_suff = parse_id(parts[1].strip())

        if start_num is not None and end_num is not None and start_suff == end_suff:
            ranges.append({
                "start": start_num,
                "end": end_num,
                "suffix": start_suff
            })
    return ranges


def extract_cot_and_answer(full_text):
    match = re.search(r"<think>(.*?)</think>", full_text, re.DOTALL)

    if match:
        thinking = match.group(1).strip()
        answer = re.sub(r"<think>.*?</think>", "", full_text, flags=re.DOTALL).strip()
    else:
        thinking = ""
        answer = full_text.strip()

    return thinking, answer


def process_excel_multirange(input_path, output_path, range_config_str):
    print(f"Loading data from {input_path}...")

    try:
        df = pd.read_excel(input_path)
    except Exception:
        df = pd.read_csv(str(input_path).replace(".xlsx", ".csv"))

    for col in ["id", "Prompt"]:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    target_ranges = parse_range_string(range_config_str)

    df[["id_num", "id_suffix"]] = df["id"].apply(lambda x: pd.Series(parse_id(x)))

    master_mask = pd.Series(False, index=df.index)
    for rng in target_ranges:
        range_mask = (
            (df["id_num"] >= rng["start"]) &
            (df["id_num"] <= rng["end"]) &
            (df["id_suffix"] == rng["suffix"])
        )
        master_mask = master_mask | range_mask

    rows_to_process = df[master_mask]
    print(f"Found {len(rows_to_process)} rows matching criteria.")

    if len(rows_to_process) == 0:
        df.drop(columns=["id_num", "id_suffix"], inplace=True)
        return

    for index, row in rows_to_process.iterrows():
        current_id = row["id"]
        base_prompt = row.get("Prompt", "")
        if pd.isna(base_prompt):
            base_prompt = "No prompt found."

        system_instruction = (
            "You are a helpful assistant. "
            "Provide a concise answer to the user."
        )

        print(f"Processing {current_id} with {MODEL_NAME}...")

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": str(base_prompt)}
                ],
                stream=False
            )

            full_content = response.choices[0].message.content or ""
            thinking, answer = extract_cot_and_answer(full_content)

            df.at[index, "CoT"] = thinking
            df.at[index, "Answer"] = answer

        except Exception as e:
            print(f"Failed to process {current_id}: {e}")

    df.drop(columns=["id_num", "id_suffix"], inplace=True)
    print(f"Saving updated data to {output_path}...")
    df.to_excel(output_path, index=False)
    print("Done!")


if __name__ == "__main__":
    process_excel_multirange(INPUT_FILE, OUTPUT_FILE, TARGET_RANGES_STR)