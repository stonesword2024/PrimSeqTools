import tempfile
import unittest
from pathlib import Path

from genome_tools.fasta_splitter import split_fasta
from genome_tools.primer_checker import check_primers
from genome_tools.sequence_searcher import search_sequence_across_genome
from genome_tools.utils import iter_fasta_records, load_primers_from_file, reverse_complement


def write_text(path: Path, text: str) -> Path:
    path.write_text(text, encoding="utf-8")
    return path


class CoreTests(unittest.TestCase):
    def test_iter_fasta_records_and_reverse_complement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fasta = write_text(tmp_path / "genome.fa", ">chr1 first\nATGC\nNN\n>chr2\nccgg\n")

            records = list(iter_fasta_records(fasta))

            self.assertEqual([record.name for record in records], ["chr1", "chr2"])
            self.assertEqual(records[0].sequence, "ATGCNN")
            self.assertEqual(reverse_complement("ATGC"), "GCAT")

    def test_split_fasta_writes_standard_fasta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fasta = write_text(tmp_path / "genome.fa", ">chr 1\nATGCATGC\n>chr2\nTTAA\n")
            output_dir = tmp_path / "split"

            paths = split_fasta(fasta, output_dir)

            self.assertEqual([path.name for path in paths], ["chr.fa", "chr2.fa"])
            self.assertTrue((output_dir / "chr.fa").read_text(encoding="utf-8").startswith(">chr 1\n"))

    def test_search_sequence_across_genome(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fasta = write_text(tmp_path / "genome.fa", ">chr1\nATATAT\n")

            results = search_sequence_across_genome(fasta, tmp_path / "out", "ATAT", min_len=1)

            self.assertEqual(
                [(row["Chromosome"], row["Start"], row["End"]) for row in results],
                [("chr1", 1, 4), ("chr1", 3, 6)],
            )
            self.assertTrue((tmp_path / "out" / "matched_results.csv").exists())

    def test_primer_checker_accepts_csv_and_warns_multiple_hits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fasta = write_text(tmp_path / "genome.fa", ">chr1\nATGCATGC\n")
            primer_csv = write_text(tmp_path / "primers.csv", "Direction,Sequence\nforward,ATGC\n")
            primers = load_primers_from_file(primer_csv)

            results = check_primers(fasta, tmp_path / "out", primers)

            self.assertEqual(len(results), 2)
            self.assertEqual(results[0]["Primer"], "ATGC")
            self.assertTrue((tmp_path / "out" / "primer_matches.csv").exists())


if __name__ == "__main__":
    unittest.main()
