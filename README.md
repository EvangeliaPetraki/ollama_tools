# Ollama Tools

`ollama_tools` is a small Python project for running local PDF summarization and multi-document policy analysis with an Ollama model.

## Features

- Summarize a single PDF into a text report
- Analyze all PDFs in a folder and synthesize a cross-document policy evaluation
- Reuse shared PDF extraction and chunking utilities
- Run as a package or through a console command

## Installation

Create and activate a virtual environment, then install the project from the repository root:

```bash
pip install -e .
```

Make sure Ollama is running locally and that the target model is available, for example:

```bash
ollama pull llama3
```

## Usage

Summarize one PDF:

```bash
python -m ollama_tools summary path/to/document.pdf
```

Analyze a directory of PDFs:

```bash
python -m ollama_tools analyze path/to/pdf_directory
```

You can also use the installed console script:

```bash
ollama-tools summary path/to/document.pdf --model llama3
ollama-tools analyze path/to/pdf_directory --output reports/policy_analysis.txt
```

## CLI Options

Both commands support:

- `--model` to select the Ollama model
- `--chunk-size` to control chunk length
- `--overlap` to control chunk overlap
- `--output` to choose the output text file

## Project Layout

```text
ollama_tools/
  __init__.py
  __main__.py
  cli.py
  pdf_utils.py
  policy_analysis.py
  summary.py
  text_utils.py
```

## Example Python Usage

```python
from ollama_tools import summarize_pdf, analyze_pdf_directory

summarize_pdf("documents/report.pdf", model="llama3")
analyze_pdf_directory("documents/policies", model="llama3")
```
