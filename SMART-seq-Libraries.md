# SMART-seq and Smart-seq2 libraries

SMART-seq / Smart-seq2 libraries (full-length cDNA from an oligo-dT primer and a template-switching oligo,
then Nextera XT tagmentation) carry sequences that the default trimming leaves in the reads. This page gives
the settings for them and explains what each part removes.

## Settings

In `input/config.yaml`:

```yaml
trimming:
  enabled: true
  # 5' end: the oligo-dT primer and the template-switching oligo (TSO)
  extra: >-
    --cutadapt_args "-g 'AAGCAGTGGTATCAACGCAGAGTACT{30};min_overlap=10' -g 'AAGCAGTGGTATCAACGCAGAGTACATGGG;min_overlap=10'"
  # after Trim Galore!: leftover Nextera, the 3' SMART primer, and poly-T/A reads
  fastp:
    enabled: true
    args: >-
      --adapter_sequence CTGTCTCTTATA
      --adapter_fasta workflow/resources/adapters/smartseq2_3prime.fa
      -y -Y 30 -Q -G -l 20
```

For paired-end data add `--adapter_sequence_r2 CTGTCTCTTATA` to `fastp.args`.

Everything else stays at its default. Trim Galore! still auto-detects the 3' adapter (Nextera for these
libraries) and does the quality trimming.

## What is in the reads, and what removes it

| Sequence | Where in the read | Removed by |
|---|---|---|
| Nextera transposase adapter `CTGTCTCTTATA…` | 3' end, when the fragment is shorter than the read | Trim Galore! (auto-detected) |
| oligo-dT primer `AAGCAGTGGTATCAACGCAGAGTACT(T)30` | 5' end | `trimming.extra` (`-g …T{30}`) |
| TSO `AAGCAGTGGTATCAACGCAGAGTACATGGG` | 5' end | `trimming.extra` (`-g …ATGGG`) |
| Nextera on a read that also had a 5' primer | 3' end | fastp `--adapter_sequence` |
| SMART primer, reverse-complemented `GTACTCTGCGTTGATACCACTGCTT` | 3' end | fastp `--adapter_fasta` |
| Reads that are almost all T or A (oligo-dT primer / poly-A tail leftovers) | the whole read | fastp `-y -Y 30` (low-complexity filter) |

Why each part is needed:

- **The 5' primers.** Trim Galore! only trims 3' adapters, so the oligo-dT and TSO primers at read starts
  stay unless they are passed to cutadapt through `--cutadapt_args`. `min_overlap=10` matters: cutadapt's
  default allows a 3-base overlap, so without it every read starting with T would lose its first base.
  Quote each adapter as shown: the string is passed to the shell unquoted.
- **The second Nextera pass.** cutadapt removes one adapter per read. Once the 5' primers are in the list, a
  read that has a primer at its start and Nextera at its end gets only the primer removed. Trim Galore!'s
  `-n 2` would remove both, but Trim Galore! runs cutadapt with a 1-base minimum overlap, and two rounds of
  that cut 1–2 bases off about 15% of all reads. fastp only trims an adapter when at least 5 bases match.
- **The reverse-complemented primer.** When a cDNA fragment ends at the primer, the read runs into it in
  reverse complement. It is rare (0.03–0.12% of reads in the data below), but costs nothing to remove.
- **The poly-T/A reads.** These map, mostly to the A-rich 3' ends of L1 and B1/B2 copies, and are counted as
  TE expression. Their share differs between libraries, so they can create TE differences between samples
  that are only library quality.
- **`--adapter_sequence`** also stops fastp's own adapter auto-detection. On single-end data, if fastp
  detects no adapter (it finds none after Trim Galore!) it turns adapter trimming off, `--adapter_fasta`
  included.
- **`-Q -G -l 20`**: no second quality filter and no poly-G trimming (Trim Galore! did the quality trimming),
  and the same 20 bp minimum length as Trim Galore!. Add `--trim_poly_g` for 2-colour instruments
  (NextSeq, NovaSeq) if the FastQC poly-G track is high.

Things this setup deliberately does not do:

- **Trim poly-A from the end of normal reads.** Poly-A at the 3' end of an otherwise ordinary read is genuine
  transcript sequence; FastQC's poly-A track stays at a fraction of a percent after this setup.
- **Cut a fixed number of bases from the read start.** The first ~10 bases show Tn5 insertion bias; STAR
  soft-clips mismatches, so hard trimming only loses sequence.
- **Run fastp before Trim Galore!.** Trim Galore!'s adapter auto-detection needs the Nextera still present,
  and the poly-T reads only look low-complexity once their 5' primer is gone.

## Measured effect

On 15 mouse oocyte Smart-seq2 libraries (single-end, Nextera XT). The primer rows cover all 15; the fastp
rows come from the two libraries checked read by read.

| | Default trimming | + 5' primers | + fastp |
|---|---|---|---|
| Reads starting with a SMART primer | 2.3–5.5% | 0.02–0.06% | 0.02–0.06% |
| Reads with Nextera left (FastQC) | 0% | 0.01–0.16% | 0% |
| Reads with the reverse-complemented primer | – | 0.03–0.12% | 0.001–0.003% |
| Reads removed by fastp | – | – | 0.5–1.4% (60–70% of them ≥ 80% one base) |
| Reads shortened by fastp | – | – | 0.25–0.5% |

Before fastp, the mostly-T/A reads that mapped made up 0.7% and 3.0% of all TElocal TE counts in the two
samples checked, and could account for over half the count of some young L1 subfamilies (L1_Mus3, L1MEd,
L1Md_T) and of dozens of individual L1/B1/B2 copies. Removing the 5' primers raised unique mapping by
1–2 percentage points.

## Checking your own data

In the MultiQC report:

- **FastQC (raw input) → Overrepresented sequences:** `…GTATCAACGCAGAGTAC…` with "No Hit" is the SMART
  primer. FastQC does not know these sequences, so they never show in the adapter-content plot.
- **FastQC (trimmed)** and **FastQC (after fastp)** → Adapter Content: Nextera should be at 0% after fastp.
- **fastp → Filtered reads:** "low complexity" is the poly-T/A reads.
