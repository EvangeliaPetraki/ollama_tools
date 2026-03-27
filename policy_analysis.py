from __future__ import annotations

from pathlib import Path

from .pdf_utils import collect_pdf_files, extract_text_from_pdf, write_text
from .text_utils import chunk_text


def _chat(model: str, prompt: str) -> str:
    from ollama import chat

    response = chat(model=model, messages=[{"role": "user", "content": prompt}])
    return response.message.content.strip()


def analyze_policies_in_document(
    text: str,
    filename: str,
    model: str,
    chunk_size: int = 10_000,
    overlap: int = 500,
) -> str:
    """Extract and merge policy actions described in a document."""
    chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
    partial_findings: list[str] = []

    print(f"\nProcessing '{filename}' with {len(chunks)} chunks...")

    for index, chunk in enumerate(chunks, start=1):
        prompt = (
            f"From this section of the policy document '{filename}', "
            "list the specific policies, actions, or implementation steps described. "
            f"Provide a clear, numbered list.\n\n{chunk}"
        )
        partial_findings.append(_chat(model=model, prompt=prompt))
        print(f"   Finished chunk {index}/{len(chunks)}")

    combined = "\n\n".join(partial_findings)
    merge_prompt = (
        f"Combine and refine the following extracted points from '{filename}' into a clear, "
        "deduplicated list of proposed policies and steps:\n\n"
        f"{combined}"
    )
    return _chat(model=model, prompt=merge_prompt)


def synthesize_overall_policies(all_file_policies: dict[str, str], model: str) -> str:
    """Combine extracted policies across documents into a single evaluation."""
    combined_text = "\n\n".join(
        [
            f"Document: {filename}\nPolicies:\n{policies}"
            for filename, policies in all_file_policies.items()
        ]
    )

    prompt = (
        "Here are extracted lists of policies from several policy documents. "
        "Your task is to:\n"
        "1. Create a unified, deduplicated list of all distinct policies.\n"
        "2. For each policy, list the document(s) it appears in.\n"
        "3. Evaluate each policy briefly in terms of:\n"
        "   - Effectiveness (High, Medium, Low, or Unknown)\n"
        "   - Impact (Economic, Social, Environmental, or Multiple)\n"
        "   - Social inclusion (Who benefits or is excluded?)\n"
        "Format your answer as a table or bullet list with clear structure.\n\n"
        f"{combined_text}"
    )

    return _chat(model=model, prompt=prompt)


def analyze_pdf_directory(
    pdf_dir: str | Path,
    model: str = "llama3",
    output_file: str | Path | None = None,
    chunk_size: int = 10_000,
    overlap: int = 500,
) -> Path:
    """Analyze all PDFs in a directory and save a combined report."""
    pdf_dir = Path(pdf_dir)
    pdf_files = collect_pdf_files(pdf_dir)
    if not pdf_files:
        raise FileNotFoundError(f"No PDF files found in directory: {pdf_dir}")

    print(f"Found {len(pdf_files)} PDF files in {pdf_dir}. Starting analysis...")
    all_policies: dict[str, str] = {}

    for pdf_path in pdf_files:
        text = extract_text_from_pdf(pdf_path)
        policies = analyze_policies_in_document(
            text=text,
            filename=pdf_path.name,
            model=model,
            chunk_size=chunk_size,
            overlap=overlap,
        )
        all_policies[pdf_path.name] = policies

    print("\nSynthesizing overall policy evaluation across all files...")
    evaluation = synthesize_overall_policies(all_policies, model=model)

    if output_file is None:
        output_file = pdf_dir / "policy_analysis_results.txt"
    output_path = Path(output_file)

    parts = ["=== INDIVIDUAL POLICY SUMMARIES ===\n"]
    for filename, summary in all_policies.items():
        parts.append(f"\n--- {filename} ---\n{summary}\n")
    parts.append("\n=== CROSS-DOCUMENT POLICY EVALUATION ===\n\n")
    parts.append(evaluation)

    write_text(output_path, "".join(parts))
    print(f"\nDone. Results saved to: {output_path.resolve()}")
    return output_path
