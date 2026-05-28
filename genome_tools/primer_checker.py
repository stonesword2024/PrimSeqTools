"""Primer specificity checks against FASTA genomes."""

from __future__ import annotations

from collections import Counter
from pathlib import Path

from genome_tools.utils import (
    clean_sequence,
    find_all,
    iter_genome_records,
    mkdir_if_not_exists,
    reverse_complement,
    validate_sequence,
    write_csv,
)


PRIMER_FIELDS = [
    "Primer",
    "InputDirection",
    "SearchedSequence",
    "SearchOrientation",
    "Chromosome",
    "Start",
    "End",
    "SourceFile",
]


def _normalize_primers(primers: list[tuple[str, str]] | list[str]) -> list[tuple[str, str]]:
    normalized: list[tuple[str, str]] = []
    for primer in primers:
        if isinstance(primer, str):
            seq, direction = primer, "unknown"
        else:
            seq, direction = primer
        seq = clean_sequence(seq)
        if not seq:
            raise ValueError("Primer sequence is empty.")
        validate_sequence(seq)
        direction = direction.strip().lower()
        if direction not in {"forward", "reverse", "unknown"}:
            raise ValueError(f"Unknown primer direction: {direction}")
        normalized.append((seq, direction))
    return normalized


def _search_queries(seq: str, direction: str) -> list[tuple[str, str]]:
    if direction == "forward":
        return [(seq, "forward")]
    if direction == "reverse":
        return [(reverse_complement(seq), "reverse_complement")]
    return [(seq, "forward"), (reverse_complement(seq), "reverse_complement")]


def check_primers(
    genome_input: str | Path,
    outdir: str | Path,
    primers: list[tuple[str, str]] | list[str],
) -> list[dict[str, object]]:
    """Search primers in a FASTA file or FASTA directory."""
    output_dir = mkdir_if_not_exists(outdir)
    normalized = _normalize_primers(primers)
    hit_counter: Counter[tuple[str, str]] = Counter()
    results: list[dict[str, object]] = []

    for record in iter_genome_records(genome_input):
        record_matches = 0
        for primer_seq, input_direction in normalized:
            for searched_seq, orientation in _search_queries(primer_seq, input_direction):
                for start in find_all(record.sequence, searched_seq):
                    results.append(
                        {
                            "Primer": primer_seq,
                            "InputDirection": input_direction,
                            "SearchedSequence": searched_seq,
                            "SearchOrientation": orientation,
                            "Chromosome": record.name,
                            "Start": start + 1,
                            "End": start + len(searched_seq),
                            "SourceFile": record.source.name if record.source else "",
                        }
                    )
                    hit_counter[(primer_seq, input_direction)] += 1
                    record_matches += 1
        print(f"Searched: {record.name:<20} primer matches: {record_matches}")

    csv_path = output_dir / "primer_matches.csv"
    write_csv(csv_path, PRIMER_FIELDS, results)
    print(f"Total primer matches: {len(results)}. Results saved to: {csv_path}")

    multi_hits = [(primer, direction, count) for (primer, direction), count in hit_counter.items() if count > 1]
    if multi_hits:
        print("Multiple match warning:")
        for primer, direction, count in multi_hits:
            print(f"- {primer} ({direction}) matched {count} times")
    else:
        print("No multiple matches detected.")

    return results
