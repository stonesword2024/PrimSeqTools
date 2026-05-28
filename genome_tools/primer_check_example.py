"""Example: check primer specificity against a FASTA file."""

from genome_tools import primer_checker


genome_input = "examples/genome.fa"
output_dir = "examples/primer_search_results"
primers = [
    ("TAAGTGTAAAGTCACTGGCACCAAGTG", "unknown"),
    ("GTTGGCAGTAGCACGAATAAGAAATCAC", "unknown"),
]

primer_checker.check_primers(genome_input, output_dir, primers)
