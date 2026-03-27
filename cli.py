from __future__ import annotations

import argparse
from pathlib import Path

from .policy_analysis import analyze_pdf_directory
from .summary import summarize_pdf


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ollama-tools",
        description="Summarize and analyze policy PDFs with a local Ollama model.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Summarize one PDF document.")
    summary_parser.add_argument("pdf_path", type=Path, help="Path to the PDF file.")
    summary_parser.add_argument("--model", default="llama3", help="Ollama model name.")
    summary_parser.add_argument(
        "--chunk-size",
        type=int,
        default=4_000,
        help="Chunk size in characters.",
    )
    summary_parser.add_argument(
        "--overlap",
        type=int,
        default=500,
        help="Overlap between chunks in characters.",
    )
    summary_parser.add_argument(
        "--output",
        type=Path,
        help="Optional output text file. Defaults to <pdf>.summary.txt",
    )

    analysis_parser = subparsers.add_parser(
        "analyze",
        help="Analyze all PDFs in a directory and create a combined policy report.",
    )
    analysis_parser.add_argument("pdf_dir", type=Path, help="Directory containing PDF files.")
    analysis_parser.add_argument("--model", default="llama3", help="Ollama model name.")
    analysis_parser.add_argument(
        "--chunk-size",
        type=int,
        default=10_000,
        help="Chunk size in characters.",
    )
    analysis_parser.add_argument(
        "--overlap",
        type=int,
        default=500,
        help="Overlap between chunks in characters.",
    )
    analysis_parser.add_argument(
        "--output",
        type=Path,
        help="Optional output text file. Defaults to <pdf_dir>/policy_analysis_results.txt",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "summary":
        summarize_pdf(
            pdf_path=args.pdf_path,
            model=args.model,
            chunk_size=args.chunk_size,
            overlap=args.overlap,
            output_file=args.output,
        )
        return 0

    if args.command == "analyze":
        analyze_pdf_directory(
            pdf_dir=args.pdf_dir,
            model=args.model,
            chunk_size=args.chunk_size,
            overlap=args.overlap,
            output_file=args.output,
        )
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2
