# Chimera Edge Cases

Why TEpipe calls a transcript what it does, where the obvious rule gets it
wrong. Each case shows the transcript, the rule and the reason. The colours and
columns are those of [Chimera Shapes](Chimera-Shapes); dashed splices are new
(not in the GTF), solid ones are GTF introns.

![Legend](images/chimera-shapes/legend.svg)

| # | Case | Decision |
|---|---|---|
| [1](#1--a-last-exon-runs-on-past-its-annotated-end-into-a-te) | last exon entered at a GTF acceptor runs on into a TE | `te_terminated` · `extended` |
| [2](#2--a-te-first-exon-leaves-at-an-annotated-donor) | TE first exon leaves at a GTF donor | `te_initiated` · `extended` |
| [3](#3--one-gene-to-te-junction-is-not-a-te-exon) | a single gene→TE junction | `te_terminated`; `te_exonized` needs both junctions |
| [4](#4--a-te-exon-that-is-only-partly-te-or-spans-two-copies) | TE exon partly non-TE, or spanning two TE copies | still `te_exonized` |
| [5](#5--a-te-that-is-already-annotated-exon-sequence) | internal exon whose TE is already annotated exon sequence | `annotated`, not a new TE exon |
| [6](#6--one-transcript-several-te-exons) | one transcript, several TE-carrying exons | one row per exon |
| [7](#7--one-te-called-for-several-genes-read-through) | assembly calls one TE copy for several genes | nearest gene only |
| [8](#8--a-breakpoint-in-both-a-gene-exon-and-a-te) | breakpoint in both a gene exon and a TE | flagged `direction_ambiguous` |
| [9](#9--an-annotated-junction-out-of-a-te-in-an-internal-exon) | GTF junction out of a TE in an internal exon | typed by the exon's GTF position |

## 1 · A last exon runs on past its annotated end into a TE

![Extended last exon vs new splice into a new last exon](images/chimera-edge-cases/e1_extended_ter.svg)

**Rule (assembly screen).** A TE-carrying last exon entered at an annotated
splice acceptor (same strand, ± `breakpoint_tolerance`) is the gene's own
splicing with only the 3' end running on: `te_terminated · extended`.
`te_terminated · novel` needs a new splice into the last exon.

**Why.** An assembled transcript's unspliced end is its least reliable part.
Read-through past the gene end, intron retention, a longer 3' UTR or simply
pre-mRNA coverage can stretch it into the next TE downstream. A new splice is
direct evidence of a new last exon; a run-on end is not. `extended` keeps these
calls in the table, and in the count matrix, without counting them as new
chimeras. If the last exon is entered at a GTF acceptor and its TE is already
annotated 3' UTR sequence, the row is `te_terminated · annotated` (case 6).

## 2 · A TE first exon leaves at an annotated donor

![Extended first exon vs TE exon leaving at a new donor](images/chimera-edge-cases/e2_extended_ini.svg)

**Rule (assembly screen).** A transcript whose TSS is in a TE, but whose first
exon leaves at an annotated splice donor, is `te_initiated · extended`.
`te_initiated · novel` needs a new splice out of the TE exon.

**Why.** The mirror of case 1. Such transcripts are mostly assemblies cut short
at the 5' end that happen to start inside an annotated exon holding a TE, or
an annotated first exon stretched upstream into one. A real TE promoter
splices out of its TE exon somewhere the annotation does not.

## 3 · One gene-to-TE junction is not a TE exon

![One junction is te_terminated; both junctions make te_exonized](images/chimera-edge-cases/e3_one_vs_two.svg)

**Rule (split-read and splice-junction screens).** A junction from a gene
exon into a TE is `te_terminated`. It becomes `te_exonized` only when the
same TE exon's exit junction is also seen: back out into an exon of the same
gene, on the same strand, at most 500 bp after the entry in transcript order.

**Why.** One junction cannot show whether the transcript comes back out of
the TE. Earlier versions called a gene→TE junction `te_exonized` whenever the
gene had annotated exons further downstream, but the annotation says nothing
about *this* transcript: every TE-terminated transcript that leaves an
internal exon was mistyped. The `replaces_gene_exons = yes` on the single
junction records that the gene's later exons are not in it.

## 4 · A TE exon that is only partly TE, or spans two copies

![Partly-TE exon and an exon spanning two TE copies](images/chimera-edge-cases/e4_partial_te.svg)

**Rule.** When pairing the two junctions of case 3, the exit may leave from
non-TE sequence (`other_to_gene`) or from another TE copy, and the entry may
come into non-TE sequence (`gene_to_other`), as long as at least one of the
two junctions touches a TE. An exit from an annotated exon (`gene_to_gene`)
is the gene's own splicing and never pairs.

**Why.** Real TE exons often use a splice site just outside the TE, or sit
across two adjacent copies (an LTR and its internal part, or a TE inserted
into another). Requiring both splice sites in the same copy typed many real
exonized TEs as `te_initiated` or `te_terminated`.

## 5 · A TE that is already annotated exon sequence

![TE already inside an annotated exon vs an intronic TE adding new sequence](images/chimera-edge-cases/e5_annotated_internal.svg)

**Rule (assembly screen).** An internal exon counts as a TE exon only if its
TE adds sequence that is not annotated exon sequence **on the transcript's
strand**. An exon whose TE lies wholly inside annotated exons is the gene's own
exon: `te_exonized · annotated` when it is entered and left at GTF splices,
`novel` when a splice is new ([Chimera Shapes, case 3](Chimera-Shapes#4--novel-extended-or-annotated)).
Internal and last exons must overlap the TE itself; the breakpoint tolerance
applies to the transcript start only.

**Why.** Many genes have ordinary exons that contain a TE fragment. Calling
every transcript through such an exon a TE exon floods the table with the
annotation itself. The strand matters because an exon of an antisense gene
over the same TE says nothing about this transcript.

## 6 · One transcript, several TE exons

![A retained intron with a TE and a TE in the annotated 3' UTR: two rows](images/chimera-edge-cases/e6_two_rows.svg)

**Rule (assembly screen).** Every exon of an assembled transcript that holds
a TE is its own call. A last exon entered at an annotated splice is split in
two: the part that is annotated exon (a TE in the 3' UTR, `annotated`) and the
new part past the annotated end (`extended`, case 1).

**Why.** Earlier versions kept one call per transcript, checking the first
exon, then the last, then the internal ones. A TE in an ordinary 3' UTR then
hid every other TE event in the same transcript, such as a retained intron
holding a TE. In the count matrix, a transcript with several shapes counts
towards each of them (`n_shared_targets`).

## 7 · One TE called for several genes (read-through)

![The assembly calls one TE for two genes; the nearest is kept](images/chimera-edge-cases/e7_readthrough.svg)

**Rule (candidate table).** When the assembly screen calls one TE copy for
more than one gene, a pair found by the assembly *alone* is kept only if its
gene is the nearest of them to the TE (`te_gene_distance_bp`). Pairs any
junction screen found are always kept.

**Why.** Read-through transcripts join an upstream gene, often a paralog, to
the real chimera's exons and its TE far downstream. Each gene the read-through
passes would otherwise become a gene-TE pair of its own. The left-out pairs are
written to the run's log.

## 8 · A breakpoint in both a gene exon and a TE

![A chimeric-read breakpoint inside a gene exon that overlaps a TE](images/chimera-edge-cases/e8_ambiguous.svg)

**Rule (split-read screen).** When a breakpoint overlaps both a gene exon and
a TE, several directions fit (here `te_to_gene` or `te_to_te`). The first
match is reported and the row gets `direction_ambiguous = yes`. The type is
derived from that reported direction as usual; the flag does not change it.

**Why.** TEs sit inside gene bodies, and inside exons, all the time. Neither
reading is wrong, so TEpipe reports one and says so. `donor_hits` and
`acceptor_hits` list every gene and TE each breakpoint overlaps
(`gene:ENSG1|te:AluJb_3`): check them before relying on the label at nested or
multi-copy loci. The per-sample QC counts these as `ambiguous_direction`.

## 9 · An annotated junction out of a TE in an internal exon

![An annotated junction from a TE in an internal exon is te_exonized](images/chimera-edge-cases/e9_annotated_position.svg)

**Rule (splice-junction screen).** A junction that is a GTF intron (checked
against the GTF itself, `annotated_introns.tsv.gz`) gets
`chimera_status = annotated`, and its type comes from where the TE's exon sits
in the GTF transcripts with that intron: a first exon makes `te_initiated`, a
last exon `te_terminated`, anything else `te_exonized`.

**Why.** For new junctions the direction decides the type (out of the TE:
`te_initiated`). For an annotated junction that is wrong: a junction out of a
TE at the end of an internal exon would be called `te_initiated` and the gene's
upstream exons counted as replaced, although the GTF transcript keeps them.
STAR's own `annotated` column is not used for this check: with
`star.two_pass: cohort` it also marks every junction inserted from the pooled
first pass.
