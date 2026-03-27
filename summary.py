from __future__ import annotations

from pathlib import Path

from .pdf_utils import extract_text_from_pdf, write_text
from .text_utils import chunk_text


def _chat(model: str, prompt: str) -> str:
    from ollama import chat

    response = chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response.message.content.strip()


def summarize_chunk(chunk: str, index: int, model: str) -> str:
    """Ask the model to summarize one chunk of a document."""
    prompt = (
        f"Summarize the following part ({index}) of an academic document. "
        f"Focus on main ideas, findings, and arguments:\n\n{chunk}"
    )
    return _chat(model=model, prompt=prompt)


def combine_summaries(summaries: list[str], model: str) -> str:
    """Combine chunk-level summaries into one coherent document summary."""
    joined = "\n\n".join(
        [f"Part {index + 1} Summary:\n{summary}" for index, summary in enumerate(summaries)]
    )
    prompt = (
        "Combine the following partial summaries into one clear, concise, and cohesive "
        "summary of the full document. Avoid repetition and ensure logical flow of ideas:\n\n"
        f"{joined}"
    )
    return _chat(model=model, prompt=prompt)


def summarize_pdf(
    pdf_path: str | Path,
    model: str = "llama3",
    chunk_size: int = 4_000,
    overlap: int = 500,
    output_file: str | Path | None = None,
) -> Path:
    """Summarize a PDF and save the result to a text file."""
    pdf_path = Path(pdf_path)

    print("Extracting text from PDF...")
    text = extract_text_from_pdf(pdf_path)
    print(f"Extracted {len(text)} characters from document.")

    print("Splitting text into chunks...")
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
    print(f"Created {len(chunks)} chunks (~{chunk_size} chars each).")

    summaries: list[str] = []
    for index, chunk in enumerate(chunks, start=1):
        print(f"\nSummarizing chunk {index}/{len(chunks)}...")
        summaries.append(summarize_chunk(chunk, index, model=model))
        print(f"Finished chunk {index}.")

    print("\nCombining all summaries into final overview...")
    final_summary = combine_summaries(summaries, model=model)

    if output_file is None:
        output_file = pdf_path.with_suffix(".summary.txt")
    output_path = Path(output_file)
    write_text(output_path, final_summary)

    print(f"\nFinal summary saved to: {output_path.resolve()}")
    return output_path
