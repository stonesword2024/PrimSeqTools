"""Shared utilities for PrimSeqTools."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Sequence


FASTA_EXTENSIONS = {".fa", ".fasta", ".fna", ".ffn", ".frn"}
VALID_DNA = set("ACGTUNRYKMSWBDHV-")
COMPLEMENT_TABLE = str.maketrans(
    "ACGTUNRYKMSWBDHVacgtunrykmswbdhv",
    "TGCAANYRMKSWVHDBtgcaanyrmkswvhdb",
)


@dataclass(frozen=True)
class FastaRecord:
    """A FASTA record with a stable identifier and cleaned uppercase sequence."""

    name: str
    description: str
    sequence: str
    source: Path | None = None


def clean_sequence(seq: str) -> str:
    """Remove whitespace and uppercase a DNA sequence."""
    return re.sub(r"\s+", "", seq).upper()


def validate_sequence(seq: str, *, allow_iupac: bool = True) -> None:
    """Validate DNA sequence characters."""
    allowed = VALID_DNA if allow_iupac else set("ACGT")
    invalid = sorted(set(clean_sequence(seq)) - allowed)
    if invalid:
        raise ValueError(f"Invalid DNA character(s): {', '.join(invalid)}")


def reverse_complement(seq: str) -> str:
    """Return the reverse complement of a DNA sequence."""
    return clean_sequence(seq).translate(COMPLEMENT_TABLE)[::-1]


def mkdir_if_not_exists(path: str | Path) -> Path:
    """Create a directory if it does not already exist."""
    target = Path(path)
    target.mkdir(parents=True, exist_ok=True)
    return target


def sanitize_filename(name: str) -> str:
    """Make a FASTA header safe to use as a filename."""
    safe = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip())
    return safe.strip("._") or "sequence"


def iter_fasta_records(path: str | Path) -> Iterator[FastaRecord]:
    """Yield FASTA records from a FASTA file."""
    fasta_path = Path(path)
    name = ""
    description = ""
    seq_lines: list[str] = []

    with fasta_path.open("r", encoding="utf-8") as handle:
        for line_number, raw_line in enumerate(handle, start=1):
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith(">"):
                if name:
                    sequence = clean_sequence("".join(seq_lines))
                    validate_sequence(sequence)
                    yield FastaRecord(name, description, sequence, fasta_path)
                header = line[1:].strip()
                if not header:
                    raise ValueError(f"Empty FASTA header in {fasta_path}:{line_number}")
                name = header.split(maxsplit=1)[0]
                description = header
                seq_lines = []
            else:
                if not name:
                    raise ValueError(f"Sequence found before FASTA header in {fasta_path}:{line_number}")
                seq_lines.append(line)

    if name:
        sequence = clean_sequence("".join(seq_lines))
        validate_sequence(sequence)
        yield FastaRecord(name, description, sequence, fasta_path)


def iter_fasta_paths(input_path: str | Path) -> Iterator[Path]:
    """Yield FASTA files from a file or directory."""
    path = Path(input_path)
    if path.is_file():
        yield path
        return
    if not path.is_dir():
        raise FileNotFoundError(f"Genome input not found: {path}")

    for fasta_path in sorted(path.iterdir()):
        if fasta_path.is_file() and fasta_path.suffix.lower() in FASTA_EXTENSIONS:
            yield fasta_path


def iter_genome_records(input_path: str | Path) -> Iterator[FastaRecord]:
    """Yield FASTA records from one FASTA file or all FASTA files in a directory."""
    for fasta_path in iter_fasta_paths(input_path):
        yield from iter_fasta_records(fasta_path)


def write_fasta_record(record: FastaRecord, output_path: str | Path, *, line_width: int = 80) -> None:
    """Write one FASTA record."""
    target = Path(output_path)
    header = record.description or record.name
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(f">{header}\n")
        for start in range(0, len(record.sequence), line_width):
            handle.write(record.sequence[start : start + line_width] + "\n")


def find_all(sequence: str, query: str) -> Iterator[int]:
    """Yield zero-based start positions for all exact matches, including overlaps."""
    sequence = clean_sequence(sequence)
    query = clean_sequence(query)
    start = sequence.find(query)
    while start != -1:
        yield start
        start = sequence.find(query, start + 1)


def write_csv(path: str | Path, fieldnames: Sequence[str], rows: Iterable[dict[str, object]]) -> int:
    """Write dictionaries to CSV and return the number of rows written."""
    target = Path(path)
    count = 0
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
            count += 1
    return count


def load_primers_from_file(filepath: str | Path) -> list[tuple[str, str]]:
    """Load primers from TXT or CSV.

    TXT: one sequence per line, direction is treated as unknown.
    CSV: columns named Sequence and optionally Direction.
    """
    path = Path(filepath)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        primers: list[tuple[str, str]] = []
        with path.open("r", encoding="utf-8") as handle:
            for raw_line in handle:
                seq = clean_sequence(raw_line)
                if seq:
                    validate_sequence(seq)
                    primers.append((seq, "unknown"))
        return primers

    if suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise ValueError("CSV file has no header row.")
            columns = {column.lower(): column for column in reader.fieldnames}
            if "sequence" not in columns:
                raise ValueError("CSV must contain a Sequence column.")

            primers = []
            direction_column = columns.get("direction")
            sequence_column = columns["sequence"]
            for row_number, row in enumerate(reader, start=2):
                seq = clean_sequence(row.get(sequence_column, ""))
                if not seq:
                    continue
                validate_sequence(seq)
                direction = "unknown"
                if direction_column:
                    direction = (row.get(direction_column) or "unknown").strip().lower()
                if direction not in {"forward", "reverse", "unknown"}:
                    raise ValueError(
                        f"Unknown direction at row {row_number}: {direction}. "
                        "Use forward, reverse, or unknown."
                    )
                primers.append((seq, direction))
        return primers

    raise ValueError("Unsupported primer file format. Use .txt or .csv.")
