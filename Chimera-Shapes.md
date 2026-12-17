# Chimera Shapes

How TEpipe classifies a gene-TE chimera (v0.17 and later). Every screen (split
reads, splice junctions, assembly) writes the same four columns, so their calls
can be compared directly. The cases where the obvious rule fails, and what
TEpipe does instead, are on [Chimera Edge Cases](Chimera-Edge-Cases). In every drawing the gene reads left to right; the
top row is the genome, the bottom row the chimeric transcript.

![Legend](images/chimera-shapes/legend.svg)

## The four columns

| Column | Values | Answers |
|---|---|---|
| `chimera_type` | `te_initiated`, `te_exonized`, `te_intron_retained`, `te_terminated`, `te_only` | What the TE does in the transcript: starts it, is a new internal exon, rides in a retained intron, ends it, or is transcribed on its own |
| `chimera_status` | `novel`, `extended`, `annotated`, `antisense` | Is the structure new, a known one whose free end runs on into the TE, already in the GTF, or on the strand opposite the gene ([4](#4--novel-extended-or-annotated)) |
| `replaces_gene_exons` | `yes`, `no` | Does the TE take the place of gene exons, or is every gene exon on that side kept ([1](#1--does-the-te-replace-gene-exons)) |
| `splice_site` | `in_te`, `near_te` | Is the splice joining the TE side to the gene inside the TE, or in the same new exon up to 2 kb away ([2](#2--is-the-splice-site-in-the-te-or-next-to-it)) |

**One row per shape.** A shape is gene, TE, `chimera_type`, `chimera_status`
and `replaces_gene_exons`. Two shapes of one gene-TE pair are different
transcripts, so they are separate rows in `candidates.tsv.gz` and in the count
matrices. `found_by` / `n_screens` count the screens that found the gene-TE
pair in any shape; `shape_found_by` / `shape_n_screens` those that agree on the
row's exact shape.

## 1 · Does the TE replace gene exons?

Which exons a type can lose is fixed by the type itself: `te_initiated` the
gene's first exons, `te_terminated` its last, `te_exonized` internal ones. So
the column only says yes or no.

**`te_initiated` · `replaces_gene_exons = no`**
The TE splices into the gene's first exon. Every exon of the gene follows.

![TE upstream of the gene splices into exon 1](images/chimera-shapes/full.svg)

**`te_initiated` · `replaces_gene_exons = yes`**
The TE sits inside the gene and splices into a later exon: an alternative
promoter, and a transcript missing the gene's start.

![TE in intron 2 splices into exon 3](images/chimera-shapes/trunc.svg)

**`te_terminated` · `replaces_gene_exons = no`**
The TE comes after the gene's last exon: a new 3' end, every exon kept.

![TE after the gene's last exon](images/chimera-shapes/ter_full.svg)

**`te_terminated` · `replaces_gene_exons = yes`**
The TE sits in an intron and ends the transcript early: the gene's last exons
are lost, so the protein can lose its C-terminal end.

![TE in intron 2 ends the transcript](images/chimera-shapes/ter_trunc.svg)

**`te_exonized` · `replaces_gene_exons = no`**
The TE exon is inserted between two neighbouring exons; nothing is lost. The
junction screens call `te_exonized` only when they see both junctions of the
TE exon (in, and back out into the same gene); a single gene→TE junction is
`te_terminated`.

![TE exon inserted between exon 2 and exon 3](images/chimera-shapes/exo_ins.svg)

**`te_exonized` · `replaces_gene_exons = yes`**
The TE exon stands in for one or more internal exons.

![TE exon replaces exon 3](images/chimera-shapes/exo_rep.svg)

## 2 · Is the splice site in the TE or next to it?

The same two types, found two ways by the splice-junction screen. With
`near_te` the splice site is up to 2 kb from the TE
(`chimera.splice_junctions.te_upstream` / `te_downstream`, `max_distance`), and
reads must cover the stretch between them without a break, so TE and splice
site are one exon. `splice_site_distance_bp` gives the distance. The assembly
screen sees whole exons, not a single splice, so its rows have
`splice_site = "."`.

**`te_initiated` · `splice_site = in_te`**
The new first exon's splice site lies inside the TE.

![Splice site inside the TE, joined to a gene exon](images/chimera-shapes/ini_in.svg)

**`te_initiated` · `splice_site = near_te`**
The new first exon starts in the TE, runs past it and splices out up to 2 kb
later.

![New exon starts in the TE and splices out past it](images/chimera-shapes/ini_near.svg)

**`te_terminated` · `splice_site = in_te`**
The gene splices straight into the TE, which supplies the transcript's end.

![Gene exon splices into a site inside the TE](images/chimera-shapes/ter_in.svg)

**`te_terminated` · `splice_site = near_te`**
The gene splices into a new last exon up to 2 kb before the TE; coverage runs
on into the TE, which supplies the end.

![Gene exon splices into a new last exon that runs on into the TE](images/chimera-shapes/ter_near.svg)

## 3 · TE transcripts with no gene

From the assembly screen only. Neither has a gene partner, so neither is in
the gene-TE candidates table.

**`te_initiated` · `novel` · no gene**
Starts in a TE and splices into new exons that belong to no annotated gene.
`gene_id` and `replaces_gene_exons` are `.`. When expressed in enough samples
it gets its own count-matrix row, `TETX:<te_id>`.

![Transcript starting in a TE spliced to new exons, no gene](images/chimera-shapes/intergenic.svg)

**`te_only`**
One exon inside the TE, no splicing: the TE copy transcribed on its own.
Status and `replaces_gene_exons` are `.`. Its reads count on the TE locus row
(`TE:<te_id>:…`).

![Single unspliced exon inside the TE](images/chimera-shapes/unspliced.svg)

## 4 · novel, extended or annotated?

Two questions about the TE exon:

1. Is every splice joining it to the gene an intron in the GTF?
2. Is the TE sequence in it already inside an annotated exon?

`annotated` needs a yes to both. A new splice is `novel`. Known splices with
new TE sequence depend on where the exon is: an internal exon is a retained
intron (`te_intron_retained`, `novel`), a first or last exon is `extended`
([5](#5--extended-an-end-that-runs-past-the-annotated-exon)). The examples
below are internal exons.

| | TE sequence in an annotated exon | TE sequence new |
|---|---|---|
| **splices in the GTF** | `annotated` (case 1) | `te_intron_retained`, `novel` (case 2); first/last exon: `extended` |
| **a new splice** | `novel` (case 3) | `novel` (case 4) |

**Case 1 · `annotated`**
The gene's own exon 2 already contains the TE, and the transcript enters and
leaves it exactly as the GTF does. Nothing here is new.

![Annotated exon 2 containing a TE, entered and left at annotated splices](images/chimera-shapes/st_1.svg)

**Case 2 · `te_intron_retained` · `novel`**
Exons 2a and 2b fuse, keeping the intron between them and the TE in it. Both
splices are in the GTF, but no annotated exon contains this TE sequence.

![Exons 2a and 2b fused keeping the intron and its TE](images/chimera-shapes/st_2.svg)

**Case 3 · `novel`: a new splice into a known TE exon**
The same exon 2 with its TE, but entered at a new acceptor inside it, so its
start is skipped. The TE sequence is annotated; the way the transcript reaches
it is not.

![Annotated exon 2 containing a TE, entered at a new acceptor](images/chimera-shapes/st_3.svg)

**Case 4 · `te_exonized` · `novel`: the classic TE exon**
A TE in the intron becomes a new exon with its own new splices in and out.

![TE in the intron becomes a new exon with new splices](images/chimera-shapes/st_4.svg)

The junction screens see only the splices, never what is inside the exon, so
they answer question 1 alone: they call case 2 `annotated`, and only the
assembly screen calls `te_intron_retained`. Pre-mRNA also covers introns, so
these calls are assembly-only and weaker than a TE exon with its own new
splices. `found_by`, counted per gene-TE pair, still records that both screens
found it.

`antisense` is separate from these questions: the transcript runs on the
strand opposite the gene (for the split-read screen, only on a stranded
library). The type then comes from the junction's direction or the TE exon's
position.

## 5 · extended: an end that runs past the annotated exon

The transcript reaches the gene's last (or first) exon at the GTF splice, but
that exon does not stop where the GTF stops: it runs on into a TE. The splice
is known; the TE sequence is not. These get their own status, `extended`:
`te_terminated · extended` is a TE-extended 3' end, `te_initiated · extended` a
TE-extended 5' start.

They are kept apart from `novel` because a StringTie model's unspliced end is
its least reliable part, easily stretched by pre-mRNA and read-through
coverage. They do get a count-matrix row, modelled from the assembled
transcript.

**E1 · `te_terminated` · `extended`: last exon extended into a TE**
Entered at the GTF acceptor; the exon runs past the annotated 3' end into a TE
downstream. A longer 3' UTR, or read-through that StringTie turned into an exon
end.

![Last exon runs past its annotated end into a TE](images/chimera-shapes/ext_ter.svg)

**E2 · `te_initiated` · `extended`: first exon extended back into a TE**
Leaves at the GTF donor, but the first exon starts earlier, inside a TE
upstream of the annotated start. An upstream TSS, or a model stretched
upstream.

![First exon starts earlier, inside an upstream TE](images/chimera-shapes/ext_ini.svg)

**For comparison · `te_terminated` · `novel`: a new splice into a new last exon**
The gene splices at a new acceptor into an exon that runs into the TE. The new
splice is direct evidence, which E1 lacks, so this one is `novel`.

![Gene splices at a new acceptor into a new last exon that runs into a TE](images/chimera-shapes/ext_cmp.svg)

What separates E1 and E2 from the gene's own transcript is only where the
exon's free end stops, and no splice confirms that. The junction screens cannot
see exon ends, so they call the same pairs `annotated`.

## In the count matrix

With `count_matrix` on, each shape that is a new transcript gets a
`CHIM:<gene_id>:<te_id>:<type>:<status>[:replaces_exons|:keeps_exons]` row:

| Status | Count-matrix row |
|---|---|
| `novel` | yes, from its junctions or assembled transcripts |
| `extended` | yes, from its assembled transcripts |
| `antisense` | `te_initiated` only, from its assembled transcripts |
| `annotated` | no: the GENCODE transcript already is a target, so its reads count on the gene row |

`replaces_exons` means the shape leaves out exons of its gene, from any of the
gene's transcripts; the exon the TE overlaps does not count:

| Type | Replaced exons |
|---|---|
| `te_initiated` | every gene exon wholly upstream of the exon the TE splices into |
| `te_terminated` | every gene exon wholly downstream of the exon that splices into the TE |
| `te_exonized` | gene exons in the introns on either side of the TE exon |

`replaced_exons` in `features.tsv.gz` lists them, and the candidates explorer
marks them in each row's sketch.

A row needs its junctions, or an assembled transcript, in at least
`count_matrix.min_samples` samples. See
[`docs/count-matrix.md`](https://github.com/altintasali/TEpipe/blob/main/docs/count-matrix.md)
for which counts to use for which test.

## Labels before v0.17

| v0.16 label | v0.17 |
|---|---|
| `te_initiated` + `te_initiated_detail` `upstream` / `internal` | `te_initiated`, `replaces_gene_exons` `no` / `yes` |
| `annotated_promoter_embedded_te` | `te_initiated`, `annotated` |
| `annotated_internal_exon_embedded_te` | `te_exonized`, `annotated` |
| `annotated_terminal_exon_embedded_te` | `te_terminated`, `annotated` |
| `annotated_exon_extended_into_te` | `te_initiated` or `te_terminated` (TE in the first or last exon), `extended` |
| assembly `te_exonized` in a retained intron with GTF splices | `te_intron_retained`, `novel` |
| `annotated_*_embedded_te` entered at a new splice | same type, `novel` |
| `annotated_splice` | type from the junction's direction, `annotated` |
| `antisense_to_gene` | type from the junction's direction or TE exon, `antisense` |
| `te_initiated_intergenic` | `te_initiated`, `novel`, no gene |
| `unspliced_te_only` | `te_only` |
| split-read `te_exonized` from the annotation | `te_terminated`, `replaces_gene_exons = yes`; `te_exonized` only when both junctions of the TE exon are seen |
| — | new: `te_initiated` / `te_terminated` with `splice_site = near_te` (`te_upstream` / `te_downstream`) |
