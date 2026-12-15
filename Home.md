# TEpipe wiki

TEpipe finds TE-gene chimeras in RNA-seq. One Snakemake run takes FASTQ
files to gene + transposable element (TE) counts
([TEcount](https://github.com/mhammell-laboratory/TEtranscripts) per family,
TElocal per copy) and to gene-TE chimeric transcripts from three independent
screens, all summarised in one MultiQC report.

For a quick overview, install and first run, start with the main repo's
[README](https://github.com/altintasali/TEpipe#quick-start). This wiki holds
the detail: every config key, every output file, and how each pipeline stage
works.

## Start here

- [Installation](Installation) — pre-built environment or conda, custom paths, upgrading
- [Interpreting Your Results](Interpreting-Your-Results) — which layers are independent evidence, what each chimera signal is worth, what to open first

## Configuration & running

- [Configuration Reference](Configuration-Reference) — every `input/config.yaml` and `input/samples.csv` key
- [Command-Line Interface](Command-Line-Interface) — the `tepipe` CLI wrapper
- [Running the Pipeline](Running-the-Pipeline) — the test profile, partial targets, resuming after a failure
- [HPC and SLURM](HPC-and-SLURM) — the bundled SLURM profile, per-rule resource overrides
- [Resource Usage and Reports](Resource-Usage-and-Reports) — benchmarks, the MultiQC resource table, `--report`
- [Tool Versions](Tool-Versions) — pinned versions, running without conda
- [SMART-seq Libraries](SMART-seq-Libraries) — trimming settings for SMART-seq / Smart-seq2 data, and why each is needed

## How each stage works

- [Strandedness and STAR 2-pass](Strandedness-and-STAR-2-pass) — auto-detection, and STAR's optional 2-pass alignment
- [TEcounts Sample-QC](TEcounts-Sample-QC) — the PCA/clustering view and summary barplots
- [TElocal](TElocal) — locus-level TE quantification, setup, and locus coordinates
- [Chimera Detection](Chimera-Detection) — the three gene-TE chimera screens (split reads, assembly, splice junctions), the candidate table and chimera count matrices
- [Chimera Shapes](Chimera-Shapes) — how a chimera is classified: type, status, replaced exons and splice site, with a drawing of each shape
- [Chimera Edge Cases](Chimera-Edge-Cases) — why a transcript gets the label it does where the obvious rule fails: extensions, single junctions, read-through, ambiguous breakpoints
- [Interpreting Your Results](Interpreting-Your-Results) — reading the report once every stage has run

## Reference

- [Output Layout](Output-Layout) — the full `results/` directory tree
- [Full Pipeline Flowchart](Full-Pipeline-Flowchart) — every rule and dependency (the README has a simplified version)
