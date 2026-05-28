"""Example: split a multi-record FASTA file."""

from genome_tools import fasta_splitter


input_fasta = "examples/genome.fa"
output_dir = "examples/split_genome"

fasta_splitter.split_fasta(input_fasta, output_dir)
