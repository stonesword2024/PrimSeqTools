# PrimSeqTools

PrimSeqTools is a lightweight Python toolkit for genome FASTA splitting, primer
specificity checks, and exact DNA fragment search.

## Recently Updated: V2

Version 2 modernizes the first release while keeping the original project
history intact.

- Uses standard FASTA files instead of MATLAB `.mat` files.
- Removes SciPy and pandas from runtime requirements.
- Adds a command-line interface for reproducible workflows.
- Keeps the legacy GUI menu available through `python main_controller.py`.
- Preserves V1 as the project's first GitHub release and historical milestone.

The original V1 README is preserved in `docs/legacy/README_v1_original.md`, and
the `v1.0.0` tag remains available for the first release.

## Installation

Python 3.9 or later is recommended.

```bash
git clone https://github.com/stonesword2024/PrimSeqTools.git
cd PrimSeqTools
python3 -m pip install -e .
```

PrimSeqTools V2 has no required third-party runtime dependencies.

## Command-Line Usage

Show all commands:

```bash
primseq --help
```

Split a multi-record FASTA file:

```bash
primseq split genome.fa -o split_genome
```

Check primer specificity:

```bash
primseq primer-check genome.fa -p primers.csv -o primer_results
```

Search for an exact DNA fragment:

```bash
primseq search genome.fa -q ATGCGTACGTAG -o search_results
```

For `primer-check` and `search`, `genome.fa` can also be a directory containing
FASTA files with extensions such as `.fa`, `.fasta`, or `.fna`.

## Primer Input

Plain TXT:

```text
ATGCGTACGTAG
GCTAGCTAACGT
```

CSV:

```csv
Direction,Sequence
forward,ATGCGTACGTAG
reverse,GCTAGCTAACGT
unknown,TTGACCGTAACC
```

Valid directions are `forward`, `reverse`, and `unknown`. Unknown primers are
searched in both the input orientation and reverse-complement orientation.

## Outputs

- `split`: one `.fa` file per FASTA record.
- `primer-check`: `primer_matches.csv`.
- `search`: `matched_results.csv`.

Coordinates are 1-based and inclusive.

## Legacy GUI

The old menu-style workflow is still available:

```bash
python3 main_controller.py
```

For new analysis workflows, the `primseq` CLI is preferred because it is easier
to document, rerun, and share.

## Development

Run the test suite:

```bash
python3 -m unittest discover -s tests
```

## License

This project is licensed under the MIT License. See `LICENSE` for details.
