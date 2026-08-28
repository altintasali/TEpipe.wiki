# TEtranscripts-pipe wiki

A Snakemake workflow that quantifies genes **and** transposable elements
(TEs) from RNA-seq data with
[TEtranscripts/TEcount](https://github.com/mhammell-laboratory/TEtranscripts),
aligning with STAR and auto-detecting library strandedness via RSeQC.

For installing the environment and running your first analysis, start with
the main repo's [README](https://github.com/altintasali/TEtranscripts-pipe#quick-start)
— **Quick start** gets you from a fresh clone to a finished test run. This
wiki holds the reference-depth detail: every config key, every output file,
and how each pipeline stage actually works.

## Start here

- [Interpreting Your Results](Interpreting-Your-Results) — which layers are independent evidence, what to open first
- [Confidence Tiers](Confidence-Tiers) — what `confidence_tier` 1-4 means, and how to cut a candidate list down

## Configuration & running

- [Configuration Reference](Configuration-Reference) — every `input/config.yaml` and `input/samples.csv` key
- [Command-Line Interface](Command-Line-Interface) — the `tetranscripts-pipe` CLI wrapper
- [Running the Pipeline](Running-the-Pipeline) — the test profile, partial targets, resuming after a failure
- [HPC and SLURM](HPC-and-SLURM) — the bundled SLURM profile, per-rule resource overrides
- [Resource Usage and Reports](Resource-Usage-and-Reports) — benchmarks, the MultiQC resource table, `--report`
- [Tool Versions](Tool-Versions) — pinned versions, running without conda

## How each stage works

- [Strandedness and STAR 2-pass](Strandedness-and-STAR-2-pass) — auto-detection, and STAR's optional 2-pass alignment
- [Automatic Differential Analysis](Automatic-Differential-Analysis) — TEtranscripts + DESeq2 contrasts
- [TEcounts Sample-QC](TEcounts-Sample-QC) — the PCA/clustering view and summary barplots
- [TElocal](TElocal) — locus-level TE quantification, setup, and locus coordinates
- [Chimera Detection](Chimera-Detection) — the junction and assembly gene-TE chimera screens
- [Confidence Tiers](Confidence-Tiers) — scoring a gene-TE candidate, and what does not count as evidence
- [Interpreting Your Results](Interpreting-Your-Results) — reading the report once every stage has run

## Reference

- [Output Layout](Output-Layout) — the full `results/` directory tree
- [Full Pipeline Flowchart](Full-Pipeline-Flowchart) — every rule and dependency (the README has a simplified version)
