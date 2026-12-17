# Interpreting Your Results

A finished run has many sections that mention TEs: TEcount, TElocal, three
chimera screens and the candidate table that joins them. It is easy to read
them as several confirmations of the same finding when most of them are not
independent. This page is the map: what each layer is, which ones can
corroborate each other, and what order to read them in.

The MultiQC report opens with a **Start here** section that says the same for
*your* run (which layers ran), and its **Chimera** section has a guide to what
each signal is worth.

## The two questions

The pipeline answers two separate questions off one alignment:

1. **What is expressed?** Genes and TEs, quantified by TEcount (per
   subfamily) and TElocal (per copy).
2. **Where are genes and TEs joined in one transcript?** The three chimera
   screens.

Most misreadings come from treating an answer to question 1 as evidence for
question 2, or the other way round. A TE subfamily being highly expressed is
*not* evidence that it forms chimeras; a chimeric junction is *not* evidence
that the TE is expressed at any meaningful level.

## What is independent evidence, and what isn't

```
                    results/star/{sample}_Aligned.out.bam
                    (ONE main alignment -- almost everything shares it)
                                     |
        +-----------------+----------+---------+----------------------+
        |                 |                    |                      |
   EXPRESSION        SPLIT READS          SPLICE JUNCTIONS        ASSEMBLY
        |          (STAR chimeric       (STAR SJ.out.tab)     (own STAR pass
   +----+----+        reads)                   |              + StringTie)
   |         |            |                    |                      |
TEcount   TElocal         +--------------------+----------------------+
 (sub-     (per                                |
 family)  copy)                  results/chimera/candidates.tsv.gz
   |         |                   one row per chimera shape, all evidence
   +----+----+
        |
   same reads, same EM,
   two resolutions --
   NOT confirmation of each other
```

- **TEcount and TElocal are one layer, not two.** Same reads, same EM
  multi-mapper assignment, different resolution. TElocal tells you *which
  copy* drives a TEcount subfamily signal; it never independently confirms
  it. See [TElocal](TElocal).
- **The three chimera screens use different evidence** and have different
  blind spots (see [Chimera Detection](Chimera-Detection#why-three-screens)).
  The split-read and splice-junction screens both read the main alignment,
  so they are not fully independent of each other.
- **`star.two_pass` is a setting, not a result.** It improves junction
  discovery, so it changes the numbers in every screen. With
  `two_pass: cohort`, junctions found in any sample are added to every
  sample's index, so "seen in several samples" is slightly inflated. See
  [Strandedness and STAR 2-pass](Strandedness-and-STAR-2-pass).

## Why absence in one screen means little

```
  a gene-TE chimera spliced through an ORDINARY canonical intron
  ---------------------------------------------------------------
     gene exon                              TE
     ========]-----------GT......AG-----------[==========
              \___ one clean, linear splice ___/

     split reads      : INVISIBLE  (STAR aligns this fine; not chimeric)
     splice junctions : found      (it is a row in SJ.out.tab)
     assembly         : found      (if StringTie can build the transcript)


  a gene-TE join with a NON-COLINEAR breakpoint
  ---------------------------------------------------------------
     gene exon                    TE on the other strand / out of order
     ========]                    x  [==========
              \__ read cannot be explained as one alignment __/

     split reads      : found      (this IS STAR's Chimeric.out.junction)
     splice junctions : INVISIBLE  (not a normal splice)
     assembly         : INVISIBLE  (no assembler builds this structure)
```

So **absence in one screen is not evidence against a candidate.** Whether
agreement between screens is strong support is a separate question, and it
has not been settled; see the next section.

## Evidence, and one score to sort by

`candidates.tsv.gz` reports each signal as its own column and is sorted by
`evidence_score`: junction reads, the samples they come from, and an assembled
transcript whose TE exon stands above intronic coverage (formula in
[Chimera Detection](Chimera-Detection#the-candidate-table)). The score orders
candidates for a look; it draws no cutoff and does not decide which are real.
What is known about each signal so far:

| Signal | Column | What is known |
|---|---|---|
| Screens / Found by | `n_screens`, `found_by` | Different blind spots should make agreement strong support, but on one biased subset (split-read pairs, 4-sample mouse run) split-read + assembly agreement came out near chance. In the 84-sample cohort, the sense bias of LTR `te_initiated` calls rose with screen agreement. |
| Splice motif | `screen_evidence`: `cr_canonical`, `sj_canonical` | Real introns are almost all canonical; template switching, ligation and PCR chimeras are not. The absolute rate is low (see below). When the SJ screen requires canonical junctions (default), agreement with it partly selects for the motif by construction. |
| Assembly strand | `screen_evidence`: `assembly_strand_match` | The assembled transcript is on the gene's strand. Only reachable for pairs the assembly screen found. |
| Replicated | `corroboration`: `multi_sample` | Seen in more than one sample. A sequence-driven template switch recurs across libraries too, so recurrence alone does not separate real from reproducible. |
| TE orientation | `te_orientation`, `te_position` | An LTR promoter driving a gene should be sense to it. Compare groups of pairs against the background for their position; one pair's orientation proves nothing. |
| TElocal expressed | `corroboration`: `telocal_expressed` | Not validated. On one run 91% of split-read pairs had an expressed TE locus, and those had a *lower* splice-motif rate (6.7% vs 10.2%). |
| Read depth | `cr_reads`, `sj_reads` | Enters `evidence_score`, where it is the strongest single signal. On its own it is not enough: a hot PCR chimera is often the deepest event in a run, so read it together with the splice motif and the samples. |
| TE mappability | `te_mappability`, `te_mappability_bin` | Calls on `repetitive` copies are wrong more often, mostly assembly-only calls with no junction read on paralogous genes. A repetitive copy with `sj_reads` 0 is the combination to look at twice. |
| TE vs intron depth | `assembly_te_cov_vs_intron` | Near 1, the TE exon is covered no more than the gene's introns: what pre-mRNA gives. Higher values support a real exon. Assembly calls only. |

The measurements, their cohorts and their restrictions are in
[`docs/chimera-evidence.md`](https://github.com/altintasali/TEpipe/blob/main/docs/chimera-evidence.md).

**The splice-motif rate is low by nature.** On real data only a small share of
*all* chimeric reads carries a motif (about 5% in a mouse run). That is
expected and does not mean the run failed. What matters is enrichment, measured
against the right background.

**Compare within a donor group, not against `other`.** The donor side alone
moves the canonical rate a great deal, so `gene_to_te` vs `other` credits the
class for its donor being a gene at all. Measured on a real run:

| Donor | Class | Canonical | vs its own donor group |
|---|---|---|---|
| gene | `gene_to_te` | 10.0% | **1.19×** |
| gene | `gene_to_gene` | 8.5% | (background) |
| gene | `gene_to_other` | 8.5% | 1.00× |
| te | `te_to_gene` | 7.2% | **1.72×** |
| te | `te_to_te` | 4.2% | (background) |
| te | `te_to_other` | 2.6% | 0.63× |
| other | `other_to_gene` | 5.4% | 1.34× |
| other | `other` | 4.0% | (background) |
| other | `other_to_te` | 3.5% | 0.87× |

Both true gene↔TE directions beat their own donor group, and the two classes
with a TE but no gene partner (`te_to_other`, `other_to_te`) fall *below*
theirs. That pattern is the evidence the classification is capturing
something real. The margin is modest — well under 2× — not several-fold; the
2.5× you get by comparing `gene_to_te` against `other` is mostly the donor
confounder, not signal.


## What to open, in order

1. **QC first.** FastQC, STAR alignment rates, then the **Strandedness check**
   table, which flags any sample whose sample sheet disagrees with what RSeQC
   infers. A wrong strandedness silently distorts every count downstream. See
   [Strandedness and STAR 2-pass](Strandedness-and-STAR-2-pass).
2. **Sample QC.** The PCA and sample-distance heatmaps (coloured by the
   sample sheet's `condition`). If replicates do not group, fix that before
   interpreting any single feature.
3. **Expression.** TEcount for which subfamilies move, TElocal for which copy
   is responsible. TEpipe runs no differential analysis: take
   `results/tecount/` and `results/telocal/` counts into DESeq2 or edgeR. See
   [TEcounts Sample-QC](TEcounts-Sample-QC).
4. **Chimera candidates.** The report's Chimera section, or
   `results/chimera/candidates_explorer.html` for the full table. It shows
   one line per gene-TE pair, led by the shape that has a count-matrix row,
   in column groups: Pair (gene with its Ensembl id, TE copy; both stay in
   view when you scroll), Shape (type, status, which gene exons it replaces,
   and a sketch of its transcript models, junctions and the gene's exons),
   Evidence, Expression, Locus and the matrix row id. Click "▸ N more shapes"
   under the gene for the pair's other shapes, or switch to one line per
   shape; "More details" shows every other column. The search box finds any
   id (gene, `CHIM:` row, model, junction, cluster), and a cluster id lists
   its rows. Sort and filter on the
   signals your question needs, then look at candidates in a genome browser:
   each screen writes an IGV track under `igv/`, and the count matrix's
   transcript models are in `results/count_matrix/reference/chimera_models.bed`.
5. **Differential chimera usage.** The `gene_te_chimera_counts_matrix.tsv.gz`
   matrices; see
   [Counting chimeras](Chimera-Detection#counting-chimeras-for-differential-analysis).

## Common misreadings

**"The same TE shows up in TEcount, TElocal and a chimera screen: three lines
of evidence."** It is one expression measurement at two resolutions, plus one
structural observation. Two, at most.

**"Only 5% of chimeric reads are canonical, so the screen is broken."** No, the
absolute rate is low by nature. See the enrichment table above.

**"`gene_to_te` is 2.5x the `other` rate, so it's strongly enriched."** Most of
that ratio is the donor side, not the gene-TE relationship. Compare it to
`gene_to_gene` instead.

**"This candidate has 900 reads, it must be real."** Depth is the weakest
signal here. Check the splice motif, replication and orientation first.

**"The TE is expressed, so the chimera is real."** No: an expressed TE locus is
the common case, and its junctions were slightly *less* likely to carry a
splice motif.

**"Only one screen found it, so it's not real."** The screens have different
blind spots by construction. Absence in one says little.

**"`direction: gene_to_te`, so the gene is upstream."** Check
`direction_ambiguous` first. TEs sit inside gene bodies constantly, so a
breakpoint often hits both a gene and a TE; then the direction was decided by
rule order, not by evidence.

## Where each file lives

See [Output Layout](Output-Layout) for the full tree and
[Chimera Detection](Chimera-Detection) for what each chimera column means and
which per-sample file is which.
