"""Exact sequence search across FASTA genomes."""

from __future__ import annotations

from pathlib import Path

from genome_tools.utils import clean_sequence, find_all, iter_genome_records, mkdir_if_not_exists, validate_sequence, write_csv


SEARCH_FIELDS = ["Chromosome", "Start", "End", "MatchedSeq", "SourceFile"]


def search_sequence_across_genome(
    genome_input: str | Path,
    output_folder: str | Path,
    query_seq: str,
    min_len: int = 50,
    max_len: int = 5000,
) -> list[dict[str, object]]:
    """Search for an exact DNA fragment in a FASTA file or FASTA directory."""
    output_dir = mkdir_if_not_exists(output_folder)
    query = clean_sequence(query_seq)
    if not query:
        raise ValueError("Query sequence is empty.")
    validate_sequence(query)

    if len(query) < min_len:
        print(f"Warning: query is short ({len(query)} bp), so many matches are possible.")
    if len(query) > max_len:
        print(f"Warning: query is long ({len(query)} bp), so search may take longer.")

    results: list[dict[str, object]] = []
    for record in iter_genome_records(genome_input):
        match_count = 0
        for start in find_all(record.sequence, query):
            results.append(
                {
                    "Chromosome": record.name,
                    "Start": start + 1,
                    "End": start + len(query),
                    "MatchedSeq": query,
                    "SourceFile": record.source.name if record.source else "",
                }
            )
            match_count += 1
        print(f"Searched: {record.name:<20} matches: {match_count}")

    csv_path = output_dir / "matched_results.csv"
    write_csv(csv_path, SEARCH_FIELDS, results)
    print(f"Total matches: {len(results)}. Results saved to: {csv_path}")
    return results


def user_gui_input_and_search() -> None:
    """Legacy GUI entry point kept for users who still run this module directly."""
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog

    root = tk.Tk()
    root.withdraw()

    genome_input = filedialog.askopenfilename(title="Select a genome FASTA file")
    if not genome_input:
        genome_input = filedialog.askdirectory(title="Or select a folder containing FASTA files")
    if not genome_input:
        messagebox.showinfo("Notice", "No genome input selected. Operation cancelled.")
        return

    query_seq = simpledialog.askstring("Input Sequence", "Please enter the DNA sequence to search:")
    if not query_seq:
        messagebox.showinfo("Notice", "No sequence entered. Operation cancelled.")
        return

    output_folder = filedialog.askdirectory(title="Select the output directory for search results")
    if not output_folder:
        messagebox.showinfo("Notice", "No output folder selected. Operation cancelled.")
        return

    search_sequence_across_genome(genome_input, output_folder, query_seq)


if __name__ == "__main__":
    user_gui_input_and_search()
