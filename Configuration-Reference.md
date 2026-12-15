# Configuration Reference

You only need two files to run an analysis, created from the committed
`.example` templates (both are gitignored, so each clone is a clean project):

```bash
cp config/config.example.yaml input/config.yaml
cp config/samples.example.csv input/samples.csv
```

## `input/config.yaml`

Reference paths and tool options (detailed comments and examples live in
`config/config.example.yaml`; this table is the quick reference):

| key | meaning |
|-----|---------|
| `ref.fasta` | genome FASTA (Ensembl/GENCODE), user-supplied in `input/`. Plain or gzipped. |
| `ref.gtf` | gene annotation GTF, user-supplied in `input/`. Plain or gzipped. |
| `ref.te_gtf` | **curated** TE GTF from the TEtranscripts authors — a generic RepeatMasker GTF will *not* work (download link in `config/config.example.yaml`). Plain or gzipped. |
| `ref.sjdb_overhang` | `auto` (default) detects `max(read length) - 1` from your fastq files; set an integer to pin it. |
| `ref.decompressed_dir` | where gzipped references are decompressed to (default: `results/pipeline_info/ref_decompressed` — shared storage, `temp()`-cleaned once downstream rules finish). A node-local `/tmp` (or empty) value is **rejected at startup** while gzipped refs are in use. |
| `star.index` | where the STAR index is built — **optional**, defaults to `results/star_index` (**generated**); an existing index is honored as-is. Use `build_index` to control whether it is rebuilt. |
| `star.build_index` | `true` (default). Whether the workflow may build a STAR genome index. When `false`, the index must already exist at `star.index` or the workflow raises an error. |
| `star.extra` | alignment flags; pre-set to the TEtranscripts authors' multi-mapper recommendations. |
| `star.index_extra` | extra flags for STAR index generation, passed verbatim. |
| `star.tmpdir` | STAR's per-run scratch dir (default: OS temp dir); set to big scratch on HPC. |
| `star.two_pass` | STAR 2-pass mapping for more sensitive novel-junction detection: `none`, `per_sample` (`--twopassMode Basic`), or `cohort` (novel junctions pooled across every sample before any sample's final alignment; **default for now** -- see [Strandedness and STAR 2-pass](Strandedness-and-STAR-2-pass)). |
| `star.two_pass_min_unique_reads` | Only used when `two_pass: cohort`. Minimum combined (summed across all samples) uniquely-mapping reads a novel junction needs to survive pooling (default `3`). |
| `trimming.enabled` | run TrimGalore! before STAR (default `true`). `false` skips trimming — STAR reads merged/raw fastqs directly. While on, fastq names that already look trimmed (`*_trimmed*`, `*_val_[12]*`) are rejected at startup. |
| `trimming.trim_nextseq` | `--nextseq=N` for NextSeq/NovaSeq poly-G trimming; `0` (default) disables it. |
| `trimming.extra` | extra TrimGalore! flags passed verbatim. Trim Galore! only trims 3' adapters; other cutadapt options go through `--cutadapt_args` (Trim Galore! ≥ 0.6.11). Example for SMART-seq reads that start with the oligo-dT or TSO primer: `--cutadapt_args "-g 'AAGCAGTGGTATCAACGCAGAGTACT{30};min_overlap=10' -g 'AAGCAGTGGTATCAACGCAGAGTACATGGG;min_overlap=10'"` — quote each adapter, and keep `min_overlap`, or every read starting with T loses its first base. |
| `trimming.fastp.enabled` | run fastp after TrimGalore! (or on the merged/raw fastqs when trimming is off); STAR then reads fastp's output, and MultiQC adds the fastp report and a FastQC section on its output. Default `false`. |
| `trimming.fastp.args` | fastp options, passed verbatim; the pipeline adds only the files, `--thread`, `-R` (sample name) and the report paths. Default `-A -Q -G -l 20`: no adapter, quality or poly-G trimming of its own (TrimGalore! did those), 20 bp minimum length. SMART-seq setup (with the `--cutadapt_args` example above), which removes the Nextera left on reads that also had a 5' primer, the reverse-complemented SMART primer at read ends, and reads that are almost all T or A: `--adapter_sequence CTGTCTCTTATA --adapter_fasta workflow/resources/adapters/smartseq2_3prime.fa -y -Y 30 -Q -G -l 20` (on single-end data `--adapter_fasta` does nothing without `--adapter_sequence`; for paired-end add `--adapter_sequence_r2 CTGTCTCTTATA`). See [SMART-seq Libraries](SMART-seq-Libraries). |
| `strandedness.min_fraction` | confidence threshold for RSeQC auto-detection. |
| `tetranscripts.mode` | TE counting mode: `multi` (default, distribute multi-mapping reads by EM) or `uniq`. |
| `tetranscripts.extra` | extra TEcount arguments, passed verbatim. |
| `tetranscripts.qc.*` | TEcounts sample-QC view (PCA + sample clustering, on by default): `enabled`, view-only filters `min_samples_present`/`min_total_counts`/`min_events`, `pca_transform` (`vst`/`rlog`/`log2`), and `feature_class` (`TE` default / `gene` / `all`). They never remove features from the cntTables. The assignment + TE-class summary barplots are independent and always produced. |
| `telocal.enabled` | run TElocal locus-level TE quantification (default `true`, see [TElocal](TElocal)). |
| `telocal.locind` | path to a pre-built `.locInd` (plain or `.gz`). Empty (default) auto-builds it from the TE GTF into `results/telocal/telocal.locInd.gz`. |
| `telocal.indexer` | how the auto-build runs: `fast` (default; identical output, much faster) or `legacy` (TElocal's own builder). |
| `telocal.qc.*` | TElocal sample-QC view — same keys as `tetranscripts.qc.*`; default `pca_transform: log2` (locus matrices are too large for vst/rlog). |
| `chimera.chimeric_reads.enabled` | split-read screen: STAR chimeric reads from the main alignment (default `true`). See [Chimera Detection](Chimera-Detection). |
| `chimera.chimeric_reads.star` | STAR chimeric-alignment parameters (`segment_min`, `overhang_min`, `score_drop_max`, `extra`); defaults follow the TEtranscripts authors' recommendations. |
| `chimera.chimeric_reads.breakpoint_tolerance` | slack (bp) when matching a breakpoint to an exon/TE edge (default `0`). |
| `chimera.chimeric_reads.require_canonical` | only classify canonical (GT/AG) junctions as gene-TE (default `false`: TE splicing is often non-canonical). |
| `chimera.chimeric_reads.max_gene_te_distance` | chimeric-read events farther than this (bp) from the gene, or on another chromosome, stay in the screen's own tables but do not become candidates (default `200000`). |
| `chimera.chimeric_reads.qc.*` | sample-QC view of the event matrix (default **off**): `enabled`, view-only filters `min_samples_present`/`min_total_counts`/`min_events`, `pca_transform`. Also gates the assembly screen's QC view. |
| `chimera.chimeric_reads.outputs.*` | `write_igv_bed`, `write_counts_matrix`, `write_candidates_explorer` (the `candidates_explorer.html`); all default `true`. |
| `chimera.assembly.enabled` | assembly screen: StringTie on a dedicated second STAR pass (default `true`; roughly doubles alignment time and peak disk). |
| `chimera.assembly.breakpoint_tolerance` | slack (bp) when matching an assembled exon to a TE/gene-exon edge (default `5`: StringTie's exon ends are coverage-inferred). |
| `chimera.assembly.require_tss_in_te` | the transcript's own TSS must fall in the TE to call `te_initiated` and related types (default `true`). |
| `chimera.assembly.min_transcript_tpm` | not applied automatically; the threshold to use when reading `tpm_matrix.tsv.gz` yourself (default `1`). |
| `chimera.assembly.merge_min_expression` | expression floor (TPM) for `stringtie --merge` (`-T`, `-F`; default `1`, StringTie's own). Lower (e.g. `0.3`) keeps more novel structures that single samples assembled, for discovery. Also the floor the count matrix uses for assembled transcripts. |
| `chimera.assembly.outputs.*` | `write_igv_bed`, `write_gene_te_chimera_counts`; both default `true`. |
| `chimera.splice_junctions.enabled` | splice-junction screen: STAR `SJ.out.tab` from the main alignment, no extra pass (default `true`). |
| `chimera.splice_junctions.require_canonical` | only use canonical junctions (default `true`: on unstranded data the strand comes from the motif). |
| `chimera.splice_junctions.min_unique_reads` | minimum uniquely mapping reads per junction (default `1`, no filtering). |
| `chimera.splice_junctions.breakpoint_tolerance` | as above (default `0`). |
| `chimera.splice_junctions.te_upstream.*`, `.te_downstream.*` | the near-TE routes ([Chimera Detection](Chimera-Detection#the-splice-junction-screen-chimerasplice_junctions)): a new first exon whose coverage runs back to a TE (`te_initiated`), or a new last exon whose coverage runs on into one (`te_terminated`). `enabled` (default `true`), `max_distance` (`2000` bp), `min_reads` (`5` unique junction reads over all samples), `min_te_exon_ratio` (`0.5`), `min_gap_depth` (`1`). |
| `chimera.splice_junctions.qc.*`, `.outputs.*` | sample-QC view (default off); `write_igv_bed`, `write_counts_matrix`, `write_gene_te_chimera_counts` (default `true`). |
| `chimera.te_mappability` | add `te_mappability` / `te_mappability_bin` to `candidates.tsv.gz`: how uniquely the 50-mers of each called TE copy map with the run's STAR index (default `true`; one extra STAR job). |
| `count_matrix.enabled` | one salmon count matrix for genes, chimera shapes, TE-initiated transcripts with no gene and TE copies, every read counted once (default `true`; a second STAR index, ~30 GB for mouse and deleted afterwards, plus one STAR pass per sample). Skipped, with a warning, when `chimera.chimeric_reads.enabled` is false. See [`docs/count-matrix.md`](https://github.com/altintasali/TEpipe/blob/main/docs/count-matrix.md). |
| `count_matrix.min_samples` | model only calls whose junctions were seen, or whose assembled transcript is expressed, in at least this many samples (default `2`). The same rule makes the `TETX:` rows. |
| `count_matrix.te_exon_max`, `.site_exon` | longest TE exon (bp) added to a model built from one junction (default `1000`); exon length used when a junction's gene-side site is in an intron (default `300`). |
| `count_matrix.keep_index` | keep `results/count_matrix/star_index` after the run (default `false`). |
| `count_matrix.salmon_extra` | extra `salmon quant` arguments, e.g. `"--numGibbsSamples 30"` to test the salmon rows with edgeR `catchSalmon` (default empty). |
| `outputs.keep_merged_fastq` | keep the lane-concatenated fastqs (`results/fastq/`). `false` deletes them (temp()) once alignment is done. |
| `outputs.keep_trimmed_fastq` | keep the trimmed fastqs (`results/trimming/`, and `results/fastp/` when `trimming.fastp` is on). `false` deletes them (temp()) once alignment is done. |
| `outputs.keep_star_index` | keep the STAR genome index (`results/star_index/`). `false` deletes it (rm -rf) once alignment is done. |
| `outputs.keep_telocal_index` | keep the auto-built TElocal index (`results/telocal/telocal.locInd.gz`). `false` deletes it once all TElocal runs finish. Never applies to a user-provided `telocal.locind` path. |
| `outputs.keep_assembly_bam` | keep the assembly screen's dedicated BAMs (`results/chimera/assembly/per_sample/star/`). `false` deletes them once StringTie is done with them. |

## `input/samples.csv`

The design file. Columns in this exact order (an nf-core/rnaseq
samplesheet works as-is):

| column | required? | meaning |
|--------|-----------|---------|
| `sample` | yes | sample name (no spaces). **Repeated rows with the same `sample` name mean that sample's reads are split across lanes/runs (nf-core style) — they're concatenated into one fastq per read before trimming/alignment.** |
| `fastq_1` | yes | read 1 / single-end fastq(.gz). |
| `fastq_2` | no | read 2 fastq(.gz); leave empty for single-end. Paired and single-end samples can be mixed. |
| `strandedness` | no | per-sample override: `auto`, `forward`, `reverse`, `unstranded`, or TEtranscripts' `no`. Blank = `auto`. |
| `condition` | no | biological group label, used to colour the sample-QC plots. TEpipe runs no differential analysis. |

All rows of a lane-split sample must agree on `strandedness` and `condition`,
and every row must include both `fastq_1` and `fastq_2` (single-end lanes
can't be mixed with paired-end lanes for the same sample). See
`config/samples.example.csv` for a worked example.
