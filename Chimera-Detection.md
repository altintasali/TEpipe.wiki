# Chimera Detection

TEpipe looks for **gene-TE chimeric transcripts**: transcripts that join a
transposable element to a gene exon. Three independent screens look for them,
each from a different kind of evidence, so each misses different things:

| Screen | Config key | Evidence | Catches | Misses |
|---|---|---|---|---|
| **Split reads** | `chimera.chimeric_reads` | STAR chimeric reads (`Chimeric.out.junction`) | a read split between a gene and a TE; needs no annotation | chimeras spliced through a normal intron |
| **Assembly** | `chimera.assembly` | StringTie transcripts from a dedicated STAR pass | whole transcripts: where the TE sits | transcripts with too few reads to assemble |
| **Splice junctions** | `chimera.splice_junctions` | STAR `SJ.out.tab` from the main alignment | exact TE-exon joins; the GT...AG motif gives the strand | the rest of the transcript |

All three are **on by default** and switch on and off independently
(`enabled: false` under each key). To skip chimera detection entirely, turn
all three off.

All three feed one catalogue, `results/chimera/candidates.tsv.gz`, with one row
per chimera shape (see [The candidate table](#the-candidate-table) and [Chimera Shapes](Chimera-Shapes)), and the
searchable `results/chimera/candidates_explorer.html`. For how to weigh the
evidence, see [Interpreting Your Results](Interpreting-Your-Results).

> **Experimental.** The chimera screens are newer than the quantification
> part of the pipeline. Classification and report views may still change
> between releases; validate candidates before relying on them.

## Why three screens

STAR flags a read as *chimeric* only when it cannot be explained by one
linear (possibly spliced) alignment. A TE that splices into a gene through an
ordinary, canonical intron aligns as a completely normal spliced read and
never reaches the split-read screen. The assembly and splice-junction screens
exist to catch exactly that case: the assembly screen from StringTie's whole
transcripts, the splice-junction screen from STAR's own junction list, without
needing anything to assemble. In the other direction, a non-colinear join (TE
on another strand or far away) is invisible to both of those and only the
split-read screen sees it.

**When to use the assembly screen.** It pays off most on genomes with
well-annotated TEs (human, mouse), where it recovers chimeras spliced through
an ordinary intron. It can only call a chimera whose TE is already in the
annotation, while STAR's chimeric reads need no annotation at all, so on
novel or poorly annotated TEs the split-read screen is the better bet. The
cost is a second STAR pass per sample: roughly double the alignment time and
peak disk. StringTie and the classification after it are cheap by comparison.
Set `chimera.assembly.enabled: false` to skip it.

## Chimera types

Every screen describes a gene-TE call with the same four columns, so the
screens can be compared directly:

| Column | Values |
|---|---|
| `chimera_type` | `te_initiated`, `te_exonized`, `te_intron_retained`, `te_terminated`, `te_only` |
| `chimera_status` | `novel`, `extended`, `annotated`, `antisense` |
| `replaces_gene_exons` | `yes`, `no` |
| `splice_site` | `in_te`, `near_te` |

A chimera is one **shape**: gene, TE, type, status and `replaces_gene_exons`.
Different shapes of one gene-TE pair are different transcripts and get their
own rows. **[Chimera Shapes](Chimera-Shapes)** draws every shape and explains
how each column is decided, including how the v0.16 labels
(`annotated_promoter_embedded_te`, `antisense_to_gene`, …) map onto these.

For the split-read and splice-junction screens the type comes from the
junction's **direction**: out of the TE (`te_to_gene`) is `te_initiated`,
into it (`gene_to_te`) is `te_terminated`, and a TE exon whose two junctions
(in, and back out into the same gene) are both seen is `te_exonized`. Trans
events (two chromosomes) get no type.

## The split-read screen (`chimera.chimeric_reads`)

The **same** STAR alignment that feeds TEcount also reports chimeric reads
(`--chimOutType Junctions WithinBAM SoftClip`), so this screen needs no extra
alignment. Per sample, each read in `Chimeric.out.junction` is annotated
against the gene, exon and TE tracks in `results/reference/`, identical
junctions are collapsed into one event with a read count, and each event is
classified by what its two breakpoints overlap:

| `direction` | Meaning |
|---|---|
| `gene_to_te` / `te_to_gene` | a gene exon joined to a TE: the event of interest |
| `gene_to_gene`, `te_to_te` | both breakpoints in the same feature class (still recorded) |
| `gene_to_other`, `other_to_gene`, `te_to_other`, `other_to_te` | one annotated breakpoint, one unannotated |
| `other` | neither breakpoint overlaps an exon or TE |

**The non-gene-TE classes are not just noise.** STAR's "chimeric" is a purely
structural call, so these classes also collect circRNA back-splices,
read-through transcripts and PCR/ligation chimeras. Only `gene_to_te` /
`te_to_gene` are gene-TE chimeras.

Chimeric-read events on another chromosome, or farther than
`chimera.chimeric_reads.max_gene_te_distance` (default 200 kb) from the gene,
stay in this screen's own tables but do not become candidates: on a real run
97.5% of gene-TE chimeric-read events were trans or farther, the random-partner
pattern of template switching and chimeric ligation.

Nothing is filtered by read count. `require_canonical: true` restricts
gene-TE classification to canonical (GT/AG) junctions; the default keeps
everything and records the motif. The `chimera.chimeric_reads.star`
parameters (`segment_min`, `overhang_min`, `score_drop_max`) follow the
TEtranscripts authors' recommendations.

### How a breakpoint is matched to a feature

STAR does **not** report the last/first base of the aligned segment. It
reports the neighbouring **intron** base: column 2 is the first base of the
donor's intron, column 5 the last base of the acceptor's intron. The feature
edge is therefore always one step *inward* from the number in the file:

```
              DONOR SIDE (5' half)                    ACCEPTOR SIDE (3' half)
        -- exon --| intron - - - - - - - - - - - intron |-- exon --

 base:  999  1000 | 1001  1002              1999  2000 | 2001  2002
      +-----+-----+                                    +-----+-----+
      | ... |  E  |                                    |  S  | ... |
      +-----+-----+                                    +-----+-----+
              ^     ^                              ^     ^
              |     |                              |     |
     exon ENDS|     |STAR reports 1001    STAR reports   |exon STARTS
        at 1000     |(FIRST base of       2000 (LAST     at 2001
                    | the intron)         base of intron)
```

So the parser tests base `bp-1` for a donor and `bp+1` for an acceptor --
and that flips on the minus strand, where the transcript runs the other way:

```
   + strand:   exon --->| intron            intron |<--- exon
               donor tests bp-1             acceptor tests bp+1

   - strand:   intron |<--- exon            exon --->| intron
               donor tests bp+1             acceptor tests bp-1
```

`breakpoint_tolerance` widens the window around that base. It exists for
genuine annotation-convention slack, **not** to absorb coordinate error --
a breakpoint sitting exactly on a feature edge resolves at tolerance `0`.

### When the classification is ambiguous

A single breakpoint can overlap **both** a gene exon and a TE — TEs sit
inside gene bodies routinely. In that case more than one of the classes
above genuinely applies and the first matching one simply wins. Those rows
carry `direction_ambiguous = yes`, so the reported `direction` (and the
`chimera_type` derived from it) is one defensible reading of an ambiguous
locus, not the only one. The `donor_hits` / `acceptor_hits` columns always
carry the full gene+TE sets (`gene:ENSG1,ENSG2|te:AluJb_3`) — check those
before trusting a single label at multi-copy or nested-TE loci. The
per-sample QC table reports the count as `ambiguous_direction`.

### What `te_id` refers to

`te_id` is the **individual TE insertion** (`L1PA2_dup1` — the TE GTF's
`transcript_id`), not the subfamily. Three levels are reported, and they
are genuinely different:

| column | example | level |
|---|---|---|
| `te_id` | `L1PA2_dup1` | the specific insertion — joinable with TElocal |
| `te_subfamily` | `L1PA2` | the level **TEcount** reports, for cross-referencing |
| `te_family` | `L1` | the family |

The three are nested, and the TE GTF stores them in different attributes:

```
  class     LINE                          <- class_id
    |
    +-- family     L1                     <- family_id
          |
          +-- subfamily  L1PA2            <- gene_id        (TEcount's row)
                |
                +-- insertion  L1PA2_dup1   chr1:1,000-7,200   <- transcript_id
                +-- insertion  L1PA2_dup2   chr4:88,100-94,300
                +-- insertion  L1PA2_dup3   chrX:2,410-8,600
```

`te.bed` is built per **insertion**. That distinction is not cosmetic --
keying it by subfamily instead (taking min-start/max-end across every copy)
collapses a whole family of scattered insertions into one interval:

```
  per subfamily (WRONG):   chr1 |==========================| one 192 Mb interval
                                 ^dup1                ^dup2
                                 every breakpoint in between "hits L1PA2"

  per insertion (CORRECT): chr1 |=|                    |=|  ~6 kb each
                                dup1                  dup2
```

With the collapsed version the breakpoint-overlap test cannot fail, so
essentially every junction is called a TE hit. Measured on a real GRCm38
rmsk annotation, the worst such interval spanned 192,359,570 bp.


### Which per-sample file is which

Four per-sample tables in `results/chimera/chimeric_reads/per_sample/`, which are just two row-sets × two column-sets — not
four different analyses:

| File | vs. the base file | Contents |
|---|---|---|
| `{sample}_junctions.tsv.gz` | *(base)* | every chimeric junction, all directions |
| `{sample}_junctions_te-gene-chimeras.tsv.gz` | **fewer rows** | same columns, gene↔TE junctions only |
| `{sample}_junctions_with-telocal.tsv.gz` | **more columns** | same rows as the base, + TElocal locus columns |
| `{sample}_junctions_te-gene-chimeras_with-telocal.tsv.gz` | **both** | gene↔TE rows *and* TElocal columns |

The two `_with-telocal` files only exist when `telocal.enabled` is true.
Note the naming: `_` separates components, `-` joins words inside one, so
under byte-order sorting (`LC_ALL=C`, i.e. `sort` and most HPC shells) the
base file lists first with its variants grouped beneath it.


The per-sample tables merge into (all under `results/chimera/chimeric_reads/`):

- `all_events.tsv.gz`: every event across samples, with per-sample read counts.
- `te-gene-chimeras.tsv.gz`: the same, gene-TE events only.
- `counts_matrix.tsv.gz` and `cpm_matrix.tsv.gz`: events x samples.
- `canonical_enrichment.tsv.gz`: canonical-motif rate by direction.
- `igv/{sample}_junctions.bed`: an IGV track per sample
  (`chimera.chimeric_reads.outputs.write_igv_bed`, default on).

<details>
<summary><b>A worked example (1 read, 2 hits)</b></summary>

A read whose 5' segment aligns to a LINE1 element and whose 3' segment aligns to
an exon of gene *G* — a `te_to_gene` chimera:

```
  chr2 482492─482501                chr2 1005203─1005212
  TE L1PA_0123 (− strand)           gene G exon 1 (+ strand)

  5' ── A G G T T A G C T A | C C T T G G A A C G ── 3'
          └─── donor ───┘   └─── acceptor ───┘
          segment's last    segment's first
          base: 482501      base: 1005203
```

STAR's `{sample}_Chimeric.out.junction` line (one per chimeric read):

```
chr2   482501   -   chr2   1005203   +   1   0   ...
  └chrom┘ └donor bp┘ └strand┘   └acceptor bp┘ └strand┘  │   │
  (chr, donor breakpoint & strand, acceptor chrom,      │   └ repeat flag
   acceptor breakpoint & strand)                        └ junction type
                                                          (1 = canonical GT/AG)
```

The pipeline's annotation:

```
event_id:    chr2:482501:-:1005203:+:te_to_gene
direction:   te_to_gene            (5' donor → TE, 3' acceptor → gene exon)
gene_id:     ENSG000... (gene G),  strand +
te_id:       L1PA_0123,  family: L1, class: LINE
chimera_type: te_initiated          (TE donor splices into a gene exon)
reads:       7                      (7 supporting reads collapsed into one event)
canonical:   yes
gene_strand_match: yes              (forward-stranded library)
```

</details>

## The assembly screen (`chimera.assembly`)

Each sample gets a **dedicated** STAR pass with `--outSAMstrandField
intronMotif` (needed for StringTie's strand inference on unstranded data; it
drops non-canonical-junction reads from this one private BAM only). Then:
per-sample StringTie assembly, a cross-sample merge (`stringtie_merge.gtf`),
per-sample re-quantification, and classification against the same reference
tracks the other screens use.

Every exon of an assembled transcript that holds a TE is a call of its own:
a TE in the first exon makes `te_initiated`, in an internal exon
`te_exonized` (or `te_intron_retained`), in the last exon `te_terminated`, and
a single-exon transcript over a TE `te_only`. The status then follows the
two questions in [Chimera Shapes](Chimera-Shapes#4--novel-extended-or-annotated).
A transcript on the strand opposite the matched gene is `antisense`.

`require_tss_in_te` (default `true`) requires the transcript's own TSS, not
just any part of its first exon, to fall in the TE; otherwise any gene with a
TE in its 5' UTR would look TE-initiated. `breakpoint_tolerance` defaults to
5 bp because StringTie's exon ends are coverage-inferred.

Outputs, under `results/chimera/assembly/`:

- `transcripts.tsv.gz`: every classified transcript, with the full TE and gene
  overlap sets (`te_hits_all`, `gene_hits_all`).
- `transcripts_with_read_support.tsv.gz`: the same, plus
  `confirmed_by_junction_screen` and `junction_supporting_reads`.
- `counts_matrix.tsv.gz`, `cpm_matrix.tsv.gz`, `tpm_matrix.tsv.gz`:
  transcript x sample. `min_transcript_tpm` is not applied; it documents the
  threshold to use downstream.
- `gene_te_chimera_counts_matrix.tsv.gz` (+ `_annotation.tsv.gz`): see
  [Counting chimeras](#counting-chimeras-for-differential-analysis).
- `coverage.tsv.gz`: read depth over the TE part of each call against the
  gene's nearby introns (`assembly_te_cov_vs_intron` in the candidate table).
- `igv/transcripts.bed`: the TE-overlapping exon of each candidate, coloured by
  `chimera_type`.
- `per_sample/{star,assembly,quant}/`: the dedicated BAMs
  (`outputs.keep_assembly_bam`), per-sample assemblies and re-quantification.

## The splice-junction screen (`chimera.splice_junctions`)

Reads the `SJ.out.tab` files the main alignment already writes: one row per
distinct splice junction, with STAR's unique and multi-mapping read counts. No
extra alignment and nothing to assemble, so it catches the
ordinary-intron chimeras the split-read screen cannot see, even where coverage
is too low for StringTie. A junction with one end in a gene exon and the other
in a TE is a gene-TE event, typed by direction as above; an annotated GTF
intron with a splice site in a TE gets `chimera_status = annotated`.

`require_canonical` defaults to **true** here (the opposite of the split-read
screen): on unstranded data the strand comes from STAR's motif call, which only
exists for canonical junctions. `min_unique_reads` (default 1) is a floor on
uniquely mapping reads per junction.

**Near-TE routes.** Many TE-initiated transcripts start in a TE and splice out
a few hundred bp past it, and many TE-terminated ones splice into a new last
exon just before a TE that supplies the 3' end. Neither splice site is in the
TE, so the gene-TE route above cannot see them. Two extra routes name that TE
(`splice_site = near_te` in the candidate table, the distance in
`splice_site_distance_bp`; drawings in
[Chimera Shapes](Chimera-Shapes#2--is-the-splice-site-in-the-te-or-next-to-it)):

| Config | Junction | Called when | Type |
|---|---|---|---|
| `te_upstream` | out of a new first exon (donor on no exon or TE) | read coverage runs back unbroken to a TE copy within `max_distance` (2 kb) upstream of the donor | `te_initiated` |
| `te_downstream` | into a new last exon (acceptor on no exon or TE) | read coverage runs on unbroken into a TE copy within `max_distance` (2 kb) downstream of the acceptor | `te_terminated` |

Both are on by default and need `min_reads` (5) unique junction reads summed
over samples, and TE depth at least `min_te_exon_ratio` (0.5) of the new
exon's. They read the coordinate-sorted BAMs.

Outputs, under `results/chimera/splice_junctions/`: per-sample
`per_sample/{sample}_junctions.tsv.gz` and
`{sample}_junctions_te-gene-junctions.tsv.gz`, merged `all_events.tsv.gz` and
`te-gene-junctions.tsv.gz`, `counts_matrix.tsv.gz` / `cpm_matrix.tsv.gz`,
`gene_te_chimera_counts_matrix.tsv.gz` (+ `_annotation.tsv.gz`),
`te_upstream_events.tsv.gz` / `te_downstream_events.tsv.gz` (the near-TE
calls) and `igv/{sample}_junctions.bed`.

Its agreement with the other two screens has not yet been measured against a
chance rate (see
[`docs/chimera-evidence.md`](https://github.com/altintasali/TEpipe/blob/main/docs/chimera-evidence.md)).

## The candidate table

`results/chimera/candidates.tsv.gz` joins the three screens on the chimera's
**shape**: gene, TE copy, `chimera_type`, `chimera_status` and
`replaces_gene_exons` ([Chimera Shapes](Chimera-Shapes)). `te_id` is the
individual TE insertion (`L1PA2_dup1`), not the subfamily, so screens agree
only when they implicate the same copy. Only typed gene-TE calls are included;
far or trans chimeric-read events are left out, and so is an assembly-only pair
whose TE copy the assembly also joins to a nearer gene (read-through from an
upstream gene).

**Rows are sorted by `evidence_score`**, highest first. Nothing is removed,
and no cutoff is drawn: support rises smoothly with the score, so any cut is
arbitrary.

```
evidence_score = log2(reads + 1) + log2(samples + 1) / 2
               + [found by assembly]  2 + log2(assembly_te_cov_vs_intron) / 2
```

`reads` is `cr_reads + sj_reads`, `samples` the most samples either junction
screen saw the pair in; the log2 coverage ratio is clipped to [-3, 5] (0
without a ratio). Junction reads, the samples they come from, an assembled
transcript and its TE exon standing above intronic coverage were the columns
that separated real calls from false ones; a model fitted on all the columns
did no better. It ranks candidates for a look; it does not decide which are
real.

| Column | Meaning |
|---|---|
| `gene_id`, `te_id`, `chimera_type`, `chimera_status`, `replaces_gene_exons` | the shape (the row key) |
| `splice_site`, `splice_site_distance_bp` | `in_te` or `near_te`, and how far the splice site is from the TE |
| `te_subfamily`, `te_family`, `te_class` | the TE copy's annotation |
| `te_position`, `te_gene_distance_bp`, `te_orientation` | where the TE sits: `upstream`, `downstream`, `intronic`, `exonic`; gap to the gene; sense or antisense to it |
| `te_bidirectional` | the same TE copy starts transcripts on both strands (a bidirectional TE promoter) |
| `te_mappability`, `te_mappability_bin` | share of the copy's 50-mers STAR places uniquely; `unique` (≥ 0.8), `moderate`, `repetitive` (< 0.2). Calls on repetitive copies with no junction read (`sj_reads` 0) are the least reliable |
| `found_by`, `n_screens` | which screens found the gene-TE pair in any shape (`cr`, `assembly`, `sj`, "+"-joined) and how many |
| `shape_found_by`, `shape_n_screens` | the same, for this row's exact shape |
| `evidence_score` | the sort order (above) |
| `screen_evidence`, `n_screen_evidence` | screen-bound flags: `cr_canonical`, `sj_canonical` (a splice motif), `assembly_strand_match` |
| `corroboration`, `n_corroboration` | flags not tied to one screen: `multi_sample`, `telocal_expressed` |
| `cr_*` | split-read detail: events, reads, most samples, canonical, `cr_max_anchor` |
| `assembly_*` | assembly detail: transcripts and their ids, strand match, `assembly_te_acceptor_distance_bp`, `assembly_te_cov_vs_intron` (TE depth / nearby intron depth; near 1 is what pre-mRNA gives) |
| `sj_*` | splice-junction detail: events, reads, most samples, canonical, `sj_unique_fraction`, `sj_max_overhang` |
| `telocal_*` | TElocal expression of the TE locus (if TElocal ran) |

The TE mappability comes from `results/chimera/te_mappability.tsv.gz`
(`chimera.te_mappability`, default on).

`candidates_explorer.html` shows the same table, searchable and sortable
(`chimera.chimeric_reads.outputs.write_candidates_explorer`, default on). The
MultiQC report's **Chimera** section opens with it, sorted by score, followed
by a guide to what each signal is worth and each screen's own evidence.

## Counting chimeras for differential analysis

**The combined count matrix** (on by default; `count_matrix.enabled: false` skips it)
is the one to test. One salmon quantification counts every read once, on a
gene, a chimera shape (`CHIM:` rows, one per new shape seen in at least
`count_matrix.min_samples` samples), a TE-initiated transcript with no gene
(`TETX:`) or a TE copy (`TE:`):

- `results/count_matrix/counts_matrix.tsv.gz`: every row x sample.
- `results/count_matrix/features.tsv.gz`: what each row is (`kind`, gene name,
  TE annotation, classification, `novel_fraction`).
- `results/count_matrix/chimera_novel_reads_matrix.tsv.gz`: for the chimera
  and `TETX` rows, only the fragments touching the new part (the TE exon, an
  extension, a retained intron or a new splice).
- `results/count_matrix/chimera_specific_reads_matrix.tsv.gz`: the same rows,
  only the fragments spliced across a new junction, which only chimeras with
  that junction can produce (no pre-mRNA or TE background; 0 for rows with no
  new junction). A fragment counts for every row with its junction.
- `chimera_cluster` (in `features.tsv.gz` and `candidate_shapes.tsv.gz`): rows linked by a shared new
  junction or transcript model, through chains. They are likely the same chimeric RNA and rest on the
  same reads, so count significant rows once per cluster.
- `new_junctions`, `replaced_exons` and `models` (same tables): each row's new junctions as
  `chrom:intron_start-intron_end:strand` (1-based, as STAR's `SJ.out.tab`; the same key in any run on
  the same reference), the gene exons it replaces, and its transcript model ids.

Which counts answer which question (does the chimera change; does it change
apart from its gene; salmon Gibbs samples with edgeR `catchSalmon`) is in
[`docs/count-matrix.md`](https://github.com/altintasali/TEpipe/blob/main/docs/count-matrix.md).
The rows `CHIM:` gets per status are listed in
[Chimera Shapes](Chimera-Shapes#in-the-count-matrix).

**The screens' own matrices** need no extra alignment. Both use the shape as
row key, `gene_id:te_id:chimera_type:chimera_status:replaces_exons` (or
`keeps_exons`), the same name as the `CHIM:` rows without the prefix:

- `results/chimera/assembly/gene_te_chimera_counts_matrix.tsv.gz`: StringTie
  read estimates per assembled chimeric transcript, summed per shape. A
  transcript with two shapes counts towards both.
- `results/chimera/splice_junctions/gene_te_chimera_counts_matrix.tsv.gz`:
  STAR's unique reads across the shape's gene-TE junctions, summed per shape. A
  read crossing two such junctions (as in `te_exonized`) counts twice.

Do not sum the two: they count overlapping reads. Each has an
`..._annotation.tsv.gz` with gene symbol, loci and TE class. The split-read
screen's `chimeric_reads/counts_matrix.tsv.gz` is per event, not per shape.

## TElocal evidence on a junction

When `telocal` is enabled, each gene↔TE junction is annotated with whether
the TE locus at the breakpoint is actually expressed
(`telocal_count`, `telocal_locus`, `telocal_active`), and
`candidates.tsv.gz` lists `telocal_expressed` under `corroboration`. Treat it
with care: an early measurement found TE-locus expression on most gene-TE
junctions and slightly *less* often on canonical ones (see
[`docs/chimera-evidence.md`](https://github.com/altintasali/TEpipe/blob/main/docs/chimera-evidence.md)),
so it is reported, not trusted.

The join is positional: the breakpoint is looked up against an interval index
of the TElocal loci. Building that index needs each locus's coordinates —
and **a TElocal cntTable key does not generally contain them.** The key is
`transcript_id:gene_id:family_id:class_id`; only when the TE GTF's
`transcript_id` is itself a coordinate string (the mghlab prebuilt
annotations, `chr1:564318:564741(L1PA2:+)`) can coordinates be recovered from
it. An rmsk-derived GTF naming insertions `L1PA2_dup1` — the common case, and
what the auto-built index produces — yields keys with no coordinates at all.

So coordinates come from `results/telocal/telocal_locations.bed`, whose
`name` column is exactly the cntTable key. If none of the cntTable keys can
be placed, the run **fails** rather than producing an empty index that would
silently mark every locus unexpressed. The usual cause is a
`telocal.locind` built from a different TE annotation than `ref.te_gtf` —
both must describe the same insertions, since that key is the join.
