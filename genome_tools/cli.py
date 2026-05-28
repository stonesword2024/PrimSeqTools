"""Command-line interface for PrimSeqTools."""

from __future__ import annotations

import argparse
from pathlib import Path

from genome_tools.fasta_splitter import split_fasta
from genome_tools.primer_checker import check_primers
from genome_tools.sequence_searcher import search_sequence_across_genome
from genome_tools.utils import load_primers_from_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="primseq", description="FASTA splitting and exact sequence search tools.")
    parser.add_argument("--version", action="version", version="PrimSeqTools 2.0.0")
    subparsers = parser.add_subparsers(dest="command", required=True)

    split_parser = subparsers.add_parser("split", help="Split a multi-record FASTA into one FASTA per record.")
    split_parser.add_argument("input_fasta", type=Path, help="Input FASTA file.")
    split_parser.add_argument("-o", "--output-dir", type=Path, required=True, help="Output directory.")
    split_parser.add_argument("--line-width", type=int, default=80, help="FASTA line width. Default: 80.")

    primer_parser = subparsers.add_parser("primer-check", help="Check primer specificity against FASTA input.")
    primer_parser.add_argument("genome_input", type=Path, help="Genome FASTA file or folder of FASTA files.")
    primer_parser.add_argument("-p", "--primers", type=Path, required=True, help="Primer TXT or CSV file.")
    primer_parser.add_argument("-o", "--output-dir", type=Path, required=True, help="Output directory.")

    search_parser = subparsers.add_parser("search", help="Search an exact DNA fragment against FASTA input.")
    search_parser.add_argument("genome_input", type=Path, help="Genome FASTA file or folder of FASTA files.")
    search_parser.add_argument("-q", "--query", required=True, help="DNA sequence to search.")
    search_parser.add_argument("-o", "--output-dir", type=Path, required=True, help="Output directory.")
    search_parser.add_argument("--min-len", type=int, default=50, help="Short-query warning threshold. Default: 50.")
    search_parser.add_argument("--max-len", type=int, default=5000, help="Long-query warning threshold. Default: 5000.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "split":
        split_fasta(args.input_fasta, args.output_dir, line_width=args.line_width)
        return 0

    if args.command == "primer-check":
        primers = load_primers_from_file(args.primers)
        check_primers(args.genome_input, args.output_dir, primers)
        return 0

    if args.command == "search":
        search_sequence_across_genome(
            args.genome_input,
            args.output_dir,
            args.query,
            min_len=args.min_len,
            max_len=args.max_len,
        )
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
