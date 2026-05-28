"""Split multi-record FASTA files into one FASTA file per record."""

from __future__ import annotations

from pathlib import Path

from genome_tools.utils import iter_fasta_records, mkdir_if_not_exists, sanitize_filename, write_fasta_record


def split_fasta(input_fasta: str | Path, output_dir: str | Path, *, line_width: int = 80) -> list[Path]:
    """Split a FASTA file and return the created FASTA paths."""
    target_dir = mkdir_if_not_exists(output_dir)
    created: list[Path] = []

    for record in iter_fasta_records(input_fasta):
        output_path = target_dir / f"{sanitize_filename(record.name)}.fa"
        write_fasta_record(record, output_path, line_width=line_width)
        created.append(output_path)
        print(f"Saved: {record.name} ({len(record.sequence):,} bp) -> {output_path}")

    print(f"Processed {len(created)} FASTA record(s). Files saved in: {target_dir}")
    return created


def split_fasta_to_mat(input_fasta: str | Path, output_dir: str | Path) -> list[Path]:
    """Backward-compatible wrapper.

    V2 no longer writes MATLAB .mat files. This wrapper keeps old scripts from
    failing immediately and writes standard FASTA files instead.
    """
    print("PrimSeqTools V2 writes .fa files instead of .mat files.")
    return split_fasta(input_fasta, output_dir)
