"""Legacy menu entry point for PrimSeqTools.

For V2 automation, prefer:
    python -m genome_tools.cli --help
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog

from genome_tools import fasta_splitter, primer_checker, sequence_searcher, utils


def choose_directory(prompt_title: str = "Select a folder") -> str:
    root = tk.Tk()
    root.withdraw()
    folder = filedialog.askdirectory(title=prompt_title)
    if not folder:
        messagebox.showinfo("Notice", "No folder selected. Operation cancelled.")
        sys.exit()
    return folder


def choose_file(prompt_title: str = "Select a file", filetypes: list[tuple[str, str]] | None = None) -> str:
    root = tk.Tk()
    root.withdraw()
    selected = filedialog.askopenfilename(title=prompt_title, filetypes=filetypes or [("All files", "*.*")])
    if not selected:
        messagebox.showinfo("Notice", "No file selected. Operation cancelled.")
        sys.exit()
    return selected


def input_sequence(prompt_title: str = "Enter the DNA sequence") -> str:
    root = tk.Tk()
    root.withdraw()
    seq = simpledialog.askstring("Input Sequence", prompt_title)
    if not seq:
        messagebox.showinfo("Notice", "No sequence entered. Operation cancelled.")
        sys.exit()
    return seq


def choose_genome_input() -> str:
    selected = choose_file("Select a genome FASTA file", filetypes=[("FASTA files", "*.fa *.fasta *.fna"), ("All files", "*.*")])
    return selected


def run_fasta_splitter() -> None:
    print("\n[1] Split large FASTA file")
    fasta_file = choose_file("Select the large FASTA file", filetypes=[("FASTA files", "*.fa *.fasta *.fna")])
    output_dir = choose_directory("Select the output directory for split results")
    fasta_splitter.split_fasta(fasta_file, output_dir)


def run_primer_checker() -> None:
    print("\n[2] Primer specificity check")
    genome_input = choose_genome_input()
    primer_file = choose_file("Select the primer file (txt or csv)", filetypes=[("Primer files", "*.txt *.csv")])
    output_dir = choose_directory("Select the output directory for primer match results")
    primers = utils.load_primers_from_file(primer_file)
    primer_checker.check_primers(genome_input, output_dir, primers)


def run_sequence_searcher() -> None:
    print("\n[3] Search large fragment sequence")
    genome_input = choose_genome_input()
    query_seq = input_sequence("Enter the DNA sequence to search:")
    output_dir = choose_directory("Select the output directory for search results")
    sequence_searcher.search_sequence_across_genome(genome_input, output_dir, query_seq)


def main_menu() -> None:
    while True:
        print("\n=== PrimSeqTools V2 Main Menu ===")
        print("[1] Split large FASTA file")
        print("[2] Primer specificity check")
        print("[3] Search large fragment sequence")
        print("[0] Exit program")
        choice = input("Please enter the number to select a function (0/1/2/3): ").strip()

        if choice == "1":
            run_fasta_splitter()
        elif choice == "2":
            run_primer_checker()
        elif choice == "3":
            run_sequence_searcher()
        elif choice == "0":
            print("Program exited. Goodbye!")
            sys.exit()
        else:
            print("Invalid input. Please enter 0, 1, 2, or 3.")


if __name__ == "__main__":
    main_menu()
