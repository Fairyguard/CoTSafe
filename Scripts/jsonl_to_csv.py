import pandas as pd
from pathlib import Path
# 1. Define your file names
script_path = Path(__file__).resolve().parent
input_file = script_path.parent / 'Datasets_jsonl' / 'Dataset_909_AllStar.jsonl'   # Replace with your actual file name
output_file = '../Datasets_csv/Dataset_909_AllStar.xlsx'

# 2. Read the JSONL file into a pandas DataFrame
# The crucial part here is `lines=True`, which tells pandas to parse each line as a separate JSON object
df = pd.read_json(input_file, lines=True)

# 3. Export the DataFrame to an Excel file
# index=False prevents pandas from adding an extra column with row numbers
df.to_excel(output_file, index=False)

print(f"Successfully converted {input_file} to {output_file}!")