# Strandedness and STAR 2-pass

## How strandedness is resolved

1. Per-sample value from the `strandedness` column, if filled in; otherwise `auto`.
2. Only `auto` samples go through RSeQC (`samtools sort/index` -> GTF converted
   to BED12 -> `infer_experiment.py` -> `determine_strandedness.py`). The
   forward- or reverse-strand fraction must reach `strandedness.min_fraction`
   to call `forward`/`reverse`; otherwise the library is called `no`
   (unstranded).
3. For `tetranscripts_diffexp`, all samples in a contrast must resolve to the
   same strandedness value or the run fails with a clear error.

TEcount always receives raw, unsorted STAR output, per the TEtranscripts
authors' recommendation.

## STAR 2-pass mapping

With `star.two_pass: none`, STAR alignment is guided only by the junctions
annotated in `ref.gtf` -- a read spanning a real but unannotated splice
junction can end up soft-clipped or reported as a spurious chimeric split
alignment instead of a clean spliced alignment. `star.two_pass` trades extra
STAR compute for more sensitive novel-junction detection (STAR manual
section 9):

> **`cohort` is the default for now**, while this feature is being
> evaluated -- set `star.two_pass: none` to opt out and get the original,
> single-pass-only DAG.

- **`per_sample`** -- STAR's own `--twopassMode Basic`. Each sample
  independently discovers its own novel junctions in a first pass, inserts
  them into its own genome index, then re-aligns in a second pass. No other
  rules change; roughly doubles `star_align`'s runtime per sample.
- **`cohort`** -- novel junctions are pooled across *every* sample before
  any sample's final alignment (the STAR manual's "multi-sample 2-pass"
  recipe). Adds two stages: `star_align_pass1` runs a throwaway,
  BAM-less alignment per sample (`--outSAMtype None`) purely to collect
  `results/star_pass1/{sample}_SJ.out.tab`; `star_merge_junctions` pools
  every sample's novel (non-annotated) junctions, summing uniquely-mapping
  read support across samples and keeping only those reaching
  `star.two_pass_min_unique_reads` (default `3`) into
  `results/star_pass1/merged_SJ.out.tab`. Every sample's final `star_align`
  then passes that file to STAR via `--sjdbFileChrStartEnd`. A junction too
  weakly supported in any single sample to be caught by `per_sample` mode
  can still survive here if it recurs (even weakly) across the cohort --
  the tradeoff is a DAG sync point (no sample's final alignment starts until
  every sample's pass-1 has finished) and roughly 2x STAR compute plus the
  pass-1 jobs themselves.

Both modes only affect alignment sensitivity to unannotated splicing; they
do not produce a transcript/exon annotation (unlike e.g. StringTie), so
`exons.bed`/`genes.bed` for the chimera screen still come entirely from
`ref.gtf` either way.
