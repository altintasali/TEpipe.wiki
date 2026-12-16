# Output Layout

```
results/
├── fastq/{sample}_R{1,2}.fastq.gz                 # only for lane/run-split samples: concatenated lanes
├── fastqc/raw/{sample}_R{1,2}_fastqc.{html,zip}   # FastQC of the raw input (always)
├── trimming/                                      # only if trimming.enabled:
│   ├── {sample}_val_{1,2}.fq.gz                   #   trimmed reads (paired)
│   ├── {sample}_trimmed.fq.gz                     #   trimmed reads (single-end)
│   ├── {sample}_*_fastqc.{html,zip}               #   FastQC (run inside TrimGalore!)
│   └── {sample}_*_trimming_report.txt             #   TrimGalore! report
├── fastp/                                         # only if trimming.fastp.enabled:
│   ├── {sample}_R{1,2}.fastq.gz                   #   reads after fastp (paired)
│   ├── {sample}.fastq.gz                          #   reads after fastp (single-end)
│   ├── {sample}_*fastqc.{html,zip}                #   FastQC of fastp's output
│   └── {sample}.fastp.{json,html}                 #   fastp report
├── star_index/                                    # generated STAR genome index
├── star_pass1/{sample}_SJ.out.tab                 # only if star.two_pass: cohort: pass-1 junctions
├── star_pass1/merged_SJ.out.tab                   #   pooled, filtered novel junctions
├── reference/                                     # generated annotation tracks (see below):
│   ├── annotation.{genePred,bed12}                #   RSeQC gene model
│   ├── gene_id_to_name.tsv.gz                     #   gene_id -> gene_name lookup
│   ├── genes.bed, exons.bed, te.bed               #   only if a chimera screen is enabled:
│   ├── first_exons.bed, last_exons.bed            #     tracks the chimera screens test against
│   └── annotated_introns.tsv.gz                   #     GTF introns (annotated status)
├── star/
│   ├── {sample}_Aligned.out.bam                   # unsorted, fed to TEcount/TElocal
│   ├── {sample}_Aligned.sortedByCoord.out.bam(.bai)   # for RSeQC, QC and IGV
│   ├── {sample}_SJ.out.tab                        # splice junctions (splice-junction screen)
│   ├── {sample}_Chimeric.out.junction             # chimeric reads (split-read screen)
│   └── {sample}_Log.final.out                     # alignment stats -> MultiQC
├── samtools/{sample}_flagstat.txt
├── rseqc/
│   ├── {sample}_infer_experiment.txt              # raw RSeQC strandedness report
│   ├── {sample}_strandedness.txt                  # resolved no/forward/reverse
│   ├── {sample}_read_distribution.txt, *.geneBodyCoverage.*
│   └── strandedness_check_mqc.json                # declared vs inferred, mismatches flagged
├── tecount/
│   ├── {sample}.cntTable.gz                       # per-sample gene + TE (subfamily) counts
│   ├── counts_matrix.tsv.gz                       # feature x sample, every feature
│   └── qc/                                        # sample-QC view (tetranscripts.qc.enabled):
│       ├── counts_matrix.tsv.gz                   #   matrix filtered for the QC view only
│       ├── {pca_transform}_counts.tsv.gz          #   transformed matrix
│       ├── pca_*_mqc.json, heatmap_*_mqc.json     #   PCA + sample-distance heatmap
│       └── tecount_{assignment,te_class}_mqc.json #   gene-vs-TE and TE-class barplots
├── telocal/                                       # only if telocal.enabled (default):
│   ├── telocal.locInd.gz                          #   auto-built index (if telocal.locind is empty)
│   ├── {sample}.cntTable.gz                       #   per-sample locus-level TE counts
│   ├── telocal_locations.bed                      #   cntTable key -> coordinates
│   ├── counts_matrix.tsv.gz                       #   locus x sample
│   └── qc/                                        #   same layout as tecount/qc/
├── chimera/                                       # gene-TE chimeras (see Chimera Detection):
│   ├── candidates.tsv.gz                          #   ONE ROW PER CHIMERA SHAPE, all screens joined,
│   │                                              #   sorted by evidence_score
│   ├── te_mappability.tsv.gz                      #   uniqueness of each called TE copy (chimera.te_mappability)
│   ├── candidates_explorer.html                   #   the same, searchable and sortable
│   ├── qc/*_mqc.json                              #   report sections (candidates table, guide, per screen)
│   ├── chimeric_reads/                            #   split-read screen (chimera.chimeric_reads):
│   │   ├── per_sample/{sample}_junctions*.tsv.gz  #     4 per-sample tables (rows x columns variants)
│   │   ├── per_sample/{sample}_chimera_chimeric_reads_qc.tsv.gz
│   │   ├── all_events.tsv.gz                      #     every event, all samples
│   │   ├── te-gene-chimeras.tsv.gz                #     gene-TE events only
│   │   ├── counts_matrix.tsv.gz, cpm_matrix.tsv.gz    # event x sample
│   │   ├── canonical_enrichment.tsv.gz            #     splice-motif rate by direction
│   │   ├── telocal_index.pkl.gz                   #     TElocal interval index (if telocal.enabled)
│   │   └── igv/{sample}_junctions.bed             #     IGV track
│   ├── assembly/                                  #   assembly screen (chimera.assembly):
│   │   ├── per_sample/star/                       #     dedicated STAR pass (second alignment!
│   │   │                                          #     budget disk; outputs.keep_assembly_bam)
│   │   ├── per_sample/{assembly,quant}/           #     per-sample StringTie assembly + re-quantification
│   │   ├── stringtie_merge.gtf                    #     cross-sample merged assembly
│   │   ├── transcripts.tsv.gz                     #     every classified transcript
│   │   ├── transcripts_with_read_support.tsv.gz   #     + split-read support
│   │   ├── {counts,cpm,tpm}_matrix.tsv.gz         #     transcript x sample
│   │   ├── coverage.tsv.gz                        #     TE vs nearby-intron read depth per call
│   │   ├── gene_te_chimera_counts_matrix.tsv.gz   #     one row per chimera shape
│   │   ├── gene_te_chimera_counts_annotation.tsv.gz
│   │   └── igv/transcripts.bed                    #     IGV track
│   └── splice_junctions/                          #   splice-junction screen (chimera.splice_junctions):
│       ├── per_sample/{sample}_junctions.tsv.gz   #     every classified junction
│       ├── per_sample/{sample}_junctions_te-gene-junctions.tsv.gz
│       ├── all_events.tsv.gz, te-gene-junctions.tsv.gz
│       ├── counts_matrix.tsv.gz, cpm_matrix.tsv.gz
│       ├── gene_te_chimera_counts_matrix.tsv.gz   #     same key as the assembly matrix
│       ├── gene_te_chimera_counts_annotation.tsv.gz
│       ├── te_upstream_events.tsv.gz              #     near-TE te_initiated calls (te_upstream)
│       ├── te_downstream_events.tsv.gz            #     near-TE te_terminated calls (te_downstream)
│       └── igv/{sample}_junctions.bed
├── count_matrix/                                  # unless count_matrix.enabled: false (on by default):
│   ├── counts_matrix.tsv.gz                       #   genes, CHIM:, TETX:, TE: rows x sample (salmon)
│   ├── features.tsv.gz                            #   what each row is
│   ├── chimera_novel_reads_matrix.tsv.gz          #   fragments on each chimera's new part
│   ├── chimera_specific_reads_matrix.tsv.gz       #   fragments spliced across a new junction only
│   ├── candidate_shapes.tsv.gz                    #   each candidate shape: its matrix row, or why none
│   ├── reference/                                 #   targets.tsv, chimera_models.{gtf,tsv,bed}, novel_parts.tsv,
│   │                                              #   shape_status.tsv
│   ├── star/                                      #   alignments onto the targets
│   └── salmon/{sample}/                           #   per-sample salmon quantification
├── versions/rnaseq_mqc_versions.yml               # pinned tool versions -> MultiQC
├── qc/multiqc_report.html                         # THE REPORT: QC, alignment, strandedness,
│                                                  #   sample QC, chimeras, versions, resource usage
└── pipeline_info/
    ├── benchmarks/<rule>/...                      # per-rule CPU/RSS usage (-> MultiQC)
    ├── benchmark_summary_mqc.json                 # "Resource usage" table
    ├── evidence_overview_mqc.json                 # "Start here" report section
    ├── config_used_mqc.json                       # the config this run used
    └── logs/<rule>/...                            # per-rule stdout/stderr
```

## Annotation tracks under `results/reference/`

These are generated once from your GTFs and are useful on their own — all are
plain, uncompressed BED so `bedtools` and IGV can read them directly.

| File | Format | One row per | Name column |
|---|---|---|---|
| `annotation.bed12` | BED12 | transcript | transcript id |
| `genes.bed` | BED6 | gene body (min–max over all its GTF features) | `gene_id` |
| `exons.bed` | BED6 | exon | the exon's `gene_id` |
| `te.bed` | BED9 | **TE insertion** | `transcript_id` (e.g. `L1PA2_dup1`) |

`genes.bed`, `exons.bed` and `te.bed` (plus `first_exons.bed`,
`last_exons.bed` and `annotated_introns.tsv.gz`) are built whenever a chimera
screen is enabled; they are what the breakpoint and exon-overlap tests are run
against. `annotation.bed12` is built only when RSeQC strandedness
auto-detection needs it.

## Gene symbols

Every table this pipeline writes is keyed by **`gene_id`** — that is what
TEcount and TElocal report, and what all the joins depend on. With an
Ensembl or GENCODE annotation that means accessions (`ENSMUSG…`) and no
readable symbol anywhere.

`results/reference/gene_id_to_name.tsv.gz` is the lookup: two columns,
`gene_id` and `gene_name`, one row per gene, extracted once from your GTF.
Join it against anything — a counts matrix, a chimera table, a DESeq2
result:

```r
m   <- read.delim("results/tecount/counts_matrix.tsv.gz", row.names = 1)
sym <- read.delim("results/reference/gene_id_to_name.tsv.gz", row.names = 1)
rownames(m) <- ifelse(rownames(m) %in% rownames(sym),
                      sym[rownames(m), 1], rownames(m))
```

`gene_name` is **never blank** — a gene with no `gene_name` attribute falls
back to its `gene_id`, so a join never drops rows or produces unlabelled
points in a plot. If the GTF has no `gene_name` attributes at all (UCSC-style
files, where `gene_id` is already the symbol) the log says so, since a lookup
that is silently a no-op is worse than a noisy one.

This is a sidecar rather than an extra column on the counts matrices on
purpose: those are read with `read.delim(..., row.names = 1)` and coerced
with `as.matrix`, so a character column in the middle would turn the whole
matrix character and break DESeq2 — and on the default `feature_class: TE`
they hold no gene rows at all.

`te.bed` extends BED6 with three extra columns — `family`, `class`,
`subfamily` (columns 7, 8, 9) — so a locus can be filtered by TE class without
a second lookup. Note the name/subfamily split, which mirrors the TE GTF's own
convention: **column 4 is the individual insertion** and joins against TElocal
rows and the chimera screens' `te_id`, while **column 9 is the subfamily** and
joins against TEcount rows. See [TElocal](TElocal) for the subfamily-vs-locus
distinction.

Everything under `input/` (your sample sheet, config, and reference fasta/GTF
files) is supplied by you; everything under `results/` (the index, gene model,
alignments, counts, report, benchmarks, and logs) is generated by the
workflow. Per-rule logs mirror the results layout under
`results/pipeline_info/logs/` (plus
`results/pipeline_info/logs/config_resolution.log`, which records how
`sjdb_overhang`, the decompressed-reference directory, and gzipped reference
files were resolved).
