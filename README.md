# Multi-Model CoT Dataset Generator

A simple pipeline for generating **Chain-of-Thought (CoT)** and **final answers** from Excel-based prompts using multiple LLMs.

### Supported Models
- **Qwen**
- **Claude**
- **DeepSeek**

## What it does
This project reads prompts from a dataset, sends them to the selected model, and writes back:

- **CoT** — the model's reasoning / thinking process
- **Answer** — the final response

## Features
- Excel dataset processing
- Range-based ID selection
- Overwrite existing `CoT` and `Answer` columns
- Separate scripts for different model providers
- Easy environment variable setup with `.env`

## Use Cases
- AI safety research
- CoT benchmarking
- Model comparison
- Prompt-response dataset generation

## Project Structure
```bash
.
├── scripts/
├── Datasets_csv/
├── .env
└── README.md
