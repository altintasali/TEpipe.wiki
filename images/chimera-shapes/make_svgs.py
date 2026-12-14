#!/usr/bin/env python3
"""Draw the figures of the Chimera-Shapes and Chimera-Edge-Cases wiki pages.

Each figure has the genome on top and one or more transcripts below, the gene
reading left to right. Edge-case figures go to ../chimera-edge-cases/. Run from this directory: python3 make_svgs.py
Colours follow the viewer's light/dark setting (prefers-color-scheme).
"""
from html import escape

OX, GY, TY, W = 80, 44, 112, 660

STYLE = """<style>
text{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;font-size:11px;fill:#59636e}
.lab{fill:#1f2328;font-weight:600}
.dna{stroke:#c9d0cb;stroke-width:2}
.gene{fill:#2f6db3}.te{fill:#d9822b}.new{fill:#7a8f84}
.ghost{fill:none;stroke:#8c959f;stroke-dasharray:3 3}
.intron{fill:none;stroke:#1f2328;stroke-width:1.3}.newj{stroke-dasharray:4 3;stroke-width:1.6}
.cov{fill:#d9822b;opacity:.28}.mark{stroke:#1f2328;stroke-width:1.5}
.dim{stroke:#8c959f;stroke-width:1;fill:none}
@media (prefers-color-scheme:dark){
text{fill:#9198a1}.lab{fill:#e6edf3}.dna{stroke:#3d444d}
.gene{fill:#6ea3e0}.te{fill:#f0a050}.new{fill:#9fb3a8}.cov{fill:#f0a050}
.intron,.mark{stroke:#e6edf3}.ghost,.dim{stroke:#9198a1}}
</style>"""


def rect(x1, x2, y, h, cls):
    return f'<rect x="{OX + x1}" y="{y - h / 2}" width="{x2 - x1}" height="{h}" rx="2" class="{cls}"/>'


def text(x, y, t, cls=None, anchor="middle"):
    c = f' class="{cls}"' if cls else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}"{c}>{escape(t)}</text>'


def fig(s):
    h = s.get("h", 150)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
         f'role="img" aria-label="{escape(s["aria"])}"><title>{escape(s["aria"])}</title>', STYLE,
         text(0, GY + 4, "genome", "lab", "start"), text(0, TY + 4, "transcript", "lab", "start"),
         f'<line x1="{OX}" y1="{GY}" x2="{OX + 560}" y2="{GY}" class="dna"/>']
    for a, b in s.get("cov", []):
        o.append(rect(a, b, GY - 17, 10, "cov"))
    for a, b, c, *t in s.get("genome", []):
        o.append(rect(a, b, GY, 18, c))
        if t:
            o.append(text(OX + (a + b) / 2, GY + 26, t[0]))
    ex = s["tx"]
    for a, b, c in ex:
        o.append(rect(a, b, TY, 16, c))
    for i in range(len(ex) - 1):
        if ex[i][1] >= ex[i + 1][0]:
            continue  # one exon drawn in parts
        x1, x2 = OX + ex[i][1], OX + ex[i + 1][0]
        cls = "intron newj" if i in s.get("newj", []) else "intron"
        o.append(f'<path d="M{x1} {TY - 8} L{(x1 + x2) / 2} {TY - 22} L{x2} {TY - 8}" class="{cls}"/>')
    for a, b in s.get("ghost", []):
        o.append(rect(a, b, TY, 16, "ghost"))
    for x, t in s.get("marks", []):
        o.append(f'<line x1="{OX + x}" y1="{GY - 12}" x2="{OX + x}" y2="{GY + 12}" class="mark"/>')
        o.append(text(OX + x, GY - 16, t, "lab"))
    for a, b, t in s.get("dims", []):
        y = TY + 24
        o.append(f'<path d="M{OX + a} {y - 4} V{y} H{OX + b} V{y - 4}" class="dim"/>')
        o.append(text(OX + (a + b) / 2, y + 13, t))
    for x, y, t in s.get("notes", []):
        o.append(text(OX + x, y, t))
    return "\n".join(o) + "\n</svg>\n"


RS = 58  # vertical step between transcript rows (edge-case figures)


def fig_rows(s):
    """Genome row over several labelled transcript rows. Each row: label,
    tx [(start, end, class)], optional newj (splice indices drawn dashed),
    ghost [(start, end)] and note (text under the row). A genome item whose
    class ends in ' thin' is drawn half height, to show overlaps."""
    rows = s["rows"]
    extra = sum(len(r["note"]) - 1 for r in rows if isinstance(r.get("note"), list))
    h = TY + (len(rows) - 1) * RS + 40 + 14 * extra
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" '
         f'role="img" aria-label="{escape(s["aria"])}"><title>{escape(s["aria"])}</title>', STYLE,
         text(0, GY + 4, "genome", "lab", "start"),
         f'<line x1="{OX}" y1="{GY}" x2="{OX + 560}" y2="{GY}" class="dna"/>']
    for a, b, c, *lab in s.get("genome", []):
        thin = c.endswith(" thin")
        o.append(rect(a, b, GY, 9 if thin else 18, c.replace(" thin", "")))
        if lab:
            o.append(text(OX + (a + b) / 2, GY + 26, lab[0]))
    for x, lab in s.get("marks", []):
        o.append(f'<line x1="{OX + x}" y1="{GY - 12}" x2="{OX + x}" y2="{GY + 12}" class="mark"/>')
        o.append(text(OX + x, GY - 16, lab, "lab"))
    for k, r in enumerate(rows):
        y = TY + k * RS
        o.append(text(0, y + 4, r["label"], "lab", "start"))
        ex = r["tx"]
        for a, b, c in ex:
            o.append(rect(a, b, y, 16, c))
        for i in range(len(ex) - 1):
            if ex[i][1] >= ex[i + 1][0]:
                continue
            x1, x2 = OX + ex[i][1], OX + ex[i + 1][0]
            cls = "intron newj" if i in r.get("newj", []) else "intron"
            o.append(f'<path d="M{x1} {y - 8} L{(x1 + x2) / 2} {y - 22} L{x2} {y - 8}" class="{cls}"/>')
        for a, b in r.get("ghost", []):
            o.append(rect(a, b, y, 16, "ghost"))
        notes = r.get("note") or []
        for j, line in enumerate([notes] if isinstance(notes, str) else notes):
            o.append(text(OX + 280, y + 24 + 14 * j, line))
    return "\n".join(o) + "\n</svg>\n"


def legend():
    # (x, y, kind, label): boxes for exon kinds, chevrons for splices
    items = [(0, 16, "gene", "annotated gene exon"), (220, 16, "te", "TE copy"),
             (440, 16, "new", "new exon sequence, not TE"),
             (0, 44, "ghost", "gene exon the transcript skips"), (220, 44, "cov", "read coverage"),
             (440, 44, "intron", "splice in the GTF"), (440, 72, "intron newj", "new splice")]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 84" width="{W}" height="84" '
         'role="img" aria-label="Legend"><title>Legend</title>', STYLE]
    for x, y, cls, label in items:
        if cls.startswith("intron"):
            o.append(f'<path d="M{x} {y + 4} L{x + 9} {y - 5} L{x + 18} {y + 4}" class="{cls}"/>')
        else:
            o.append(f'<rect x="{x}" y="{y - 5}" width="18" height="10" rx="2" class="{cls}"/>')
        o.append(text(x + 26, y + 4, label, anchor="start"))
    return "\n".join(o) + "\n</svg>\n"


F = {
    "full": {"aria": "TE upstream of the gene splices into exon 1; all gene exons follow",
             "genome": [[10, 80, "te", "TE"], [150, 190, "gene", "exon 1"], [250, 280, "gene", "exon 2"], [350, 380, "gene", "exon 3"], [460, 530, "gene", "exon 4"]],
             "tx": [[30, 80, "te"], [150, 190, "gene"], [250, 280, "gene"], [350, 380, "gene"], [460, 530, "gene"]],
             "notes": [[340, 146, "exon 1 kept: whole gene"]]},
    "trunc": {"aria": "TE in intron 2 splices into exon 3; exons 1 and 2 are skipped",
              "genome": [[10, 50, "gene", "exon 1"], [110, 140, "gene", "exon 2"], [200, 260, "te", "TE in intron 2"], [350, 380, "gene", "exon 3"], [460, 530, "gene", "exon 4"]],
              "tx": [[220, 260, "te"], [350, 380, "gene"], [460, 530, "gene"]],
              "ghost": [[10, 50], [110, 140]],
              "notes": [[75, 146, "exons 1-2 skipped"]]},
    "ini_in": {"aria": "Splice site inside the TE, joined to a gene exon",
               "genome": [[60, 200, "te", "TE"], [360, 400, "gene", "gene exon"], [470, 530, "gene"]],
               "marks": [[170, "splice site"]],
               "tx": [[90, 170, "te"], [360, 400, "gene"], [470, 530, "gene"]]},
    "ini_near": {"aria": "New exon starts in the TE and splices out past it, within 2 kb",
                 "cov": [[90, 250]],
                 "genome": [[40, 140, "te", "TE"], [140, 250, "new"], [360, 400, "gene", "gene exon"], [470, 530, "gene"]],
                 "marks": [[250, "splice site"]],
                 "tx": [[90, 140, "te"], [140, 250, "new"], [360, 400, "gene"], [470, 530, "gene"]],
                 "dims": [[140, 250, "≤ 2 kb, unbroken coverage"]]},
    "ter_in": {"aria": "Gene exon splices into a site inside the TE, which ends the transcript",
               "genome": [[20, 80, "gene"], [150, 190, "gene", "gene exon"], [330, 480, "te", "TE"]],
               "marks": [[360, "splice site"]],
               "tx": [[20, 80, "gene"], [150, 190, "gene"], [360, 450, "te"]]},
    "ter_near": {"aria": "Gene exon splices into a new last exon that runs on into the TE",
                 "cov": [[270, 450]],
                 "genome": [[20, 80, "gene"], [150, 190, "gene", "gene exon"], [270, 380, "new"], [380, 480, "te", "TE"]],
                 "marks": [[270, "splice site"]],
                 "tx": [[20, 80, "gene"], [150, 190, "gene"], [270, 380, "new"], [380, 450, "te"]],
                 "dims": [[270, 380, "≤ 2 kb, unbroken coverage"]]},
    "ter_full": {"aria": "TE after the gene's last exon; all exons kept",
                 "genome": [[10, 50, "gene", "exon 1"], [110, 140, "gene", "exon 2"], [210, 240, "gene", "exon 3"], [310, 360, "gene", "exon 4 (last)"], [450, 530, "te", "TE"]],
                 "tx": [[10, 50, "gene"], [110, 140, "gene"], [210, 240, "gene"], [310, 340, "gene"], [470, 520, "te"]],
                 "notes": [[270, 146, "all exons kept: new 3' end"]]},
    "ter_trunc": {"aria": "TE in intron 2 ends the transcript; exons 3 and 4 skipped",
                  "genome": [[10, 50, "gene", "exon 1"], [110, 140, "gene", "exon 2"], [200, 270, "te", "TE in intron 2"], [350, 380, "gene", "exon 3"], [460, 530, "gene", "exon 4"]],
                  "tx": [[10, 50, "gene"], [110, 140, "gene"], [215, 260, "te"]],
                  "ghost": [[350, 380], [460, 530]],
                  "notes": [[440, 146, "last exons skipped"]]},
    "exo_ins": {"aria": "TE exon inserted between exon 2 and exon 3",
                "genome": [[10, 50, "gene", "exon 1"], [110, 140, "gene", "exon 2"], [220, 290, "te", "TE"], [370, 400, "gene", "exon 3"], [470, 530, "gene", "exon 4"]],
                "tx": [[10, 50, "gene"], [110, 140, "gene"], [235, 275, "te"], [370, 400, "gene"], [470, 530, "gene"]],
                "notes": [[255, 146, "inserted, nothing skipped"]]},
    "exo_rep": {"aria": "TE exon replaces exon 3",
                "genome": [[10, 50, "gene", "exon 1"], [110, 140, "gene", "exon 2"], [200, 260, "te", "TE"], [320, 350, "gene", "exon 3"], [460, 530, "gene", "exon 4"]],
                "tx": [[10, 50, "gene"], [110, 140, "gene"], [215, 250, "te"], [460, 530, "gene"]],
                "ghost": [[320, 350]],
                "notes": [[335, 146, "exon 3 skipped"]]},
    "intergenic": {"aria": "Transcript starting in a TE spliced to new exons, no gene nearby",
                   "genome": [[40, 130, "te", "TE"], [260, 300, "new", "new exon"], [420, 470, "new", "new exon"]],
                   "tx": [[70, 130, "te"], [260, 300, "new"], [420, 470, "new"]],
                   "notes": [[280, 146, "no annotated gene: own row TETX:<te_id>"]]},
    "st_1": {"aria": "Annotated exon 2 containing a TE, entered and left at annotated splices",
             "genome": [[10, 50, "gene", "exon 1"], [180, 380, "gene", "exon 2"], [250, 320, "te"], [470, 530, "gene", "exon 3"]],
             "marks": [[180, "GTF"], [380, "GTF"]],
             "tx": [[10, 50, "gene"], [180, 250, "gene"], [250, 320, "te"], [320, 380, "gene"], [470, 530, "gene"]],
             "notes": [[285, 146, "same exon as the GTF"]]},
    "st_2": {"aria": "Exons 2a and 2b fused keeping the intron and its TE; both splices annotated",
             "genome": [[10, 50, "gene", "exon 1"], [120, 170, "gene", "exon 2a"], [230, 300, "te", "TE in intron"], [360, 400, "gene", "exon 2b"], [470, 530, "gene", "exon 3"]],
             "marks": [[120, "GTF"], [400, "GTF"]],
             "tx": [[10, 50, "gene"], [120, 170, "gene"], [170, 230, "new"], [230, 300, "te"], [300, 360, "new"], [360, 400, "gene"], [470, 530, "gene"]],
             "dims": [[170, 360, "intron kept, TE inside"]]},
    "st_3": {"aria": "Annotated exon 2 containing a TE, entered at a new acceptor inside it",
             "genome": [[10, 50, "gene", "exon 1"], [180, 380, "gene", "exon 2"], [250, 320, "te"], [470, 530, "gene", "exon 3"]],
             "marks": [[180, "GTF"], [235, "new"], [380, "GTF"]],
             "tx": [[10, 50, "gene"], [235, 250, "gene"], [250, 320, "te"], [320, 380, "gene"], [470, 530, "gene"]],
             "ghost": [[180, 235]],
             "newj": [0],
             "notes": [[207, 146, "skipped"]]},
    "st_4": {"aria": "TE in the intron becomes a new exon with new splices",
             "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [250, 340, "te", "TE in intron"], [450, 530, "gene", "exon 3"]],
             "marks": [[265, "new"], [325, "new"]],
             "tx": [[10, 50, "gene"], [130, 170, "gene"], [265, 325, "te"], [450, 530, "gene"]],
             "newj": [1, 2],
             "notes": [[295, 146, "new TE exon"]]},
    "ext_ter": {"aria": "Last exon entered at the annotated acceptor runs past its annotated end into a TE",
                "cov": [[300, 520]],
                "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [300, 380, "gene", "exon 3 (last)"], [430, 520, "te", "TE"]],
                "marks": [[300, "GTF"], [380, "GTF end"]],
                "tx": [[10, 50, "gene"], [130, 170, "gene"], [300, 380, "gene"], [380, 430, "new"], [430, 500, "te"]],
                "dims": [[380, 500, "past the annotated end"]]},
    "ext_ini": {"aria": "First exon leaving at the annotated donor starts earlier, inside an upstream TE",
                "cov": [[30, 240]],
                "genome": [[30, 120, "te", "TE"], [170, 240, "gene", "exon 1"], [330, 370, "gene", "exon 2"], [460, 530, "gene", "exon 3"]],
                "marks": [[170, "GTF start"], [240, "GTF"]],
                "tx": [[50, 120, "te"], [120, 170, "new"], [170, 240, "gene"], [330, 370, "gene"], [460, 530, "gene"]],
                "dims": [[50, 170, "before the annotated start"]]},
    "ext_cmp": {"aria": "Gene splices at a new acceptor into a new last exon that runs into a TE",
                "cov": [[330, 500]],
                "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [330, 420, "new"], [420, 520, "te", "TE"]],
                "marks": [[330, "new"]],
                "tx": [[10, 50, "gene"], [130, 170, "gene"], [330, 420, "new"], [420, 500, "te"]],
                "newj": [1]},
    "unspliced": {"aria": "Single unspliced exon inside the TE",
                  "genome": [[150, 400, "te", "TE"]],
                  "tx": [[190, 360, "te"]],
                  "notes": [[275, 146, "no splice: counted on the TE locus row"]]},
}

# Chimera-Edge-Cases page: genome row + labelled transcript rows
E = {
    "e1_extended_ter": {"aria": "Last exon entered at the GTF acceptor runs past its end into a TE (extended) vs a new splice into a new last exon (novel)",
        "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [270, 340, "gene", "exon 3 (last)"], [420, 520, "te", "TE"]],
        "marks": [[270, "GTF"], [340, "GTF end"]],
        "rows": [{"label": "extended", "tx": [[10, 50, "gene"], [130, 170, "gene"], [270, 340, "gene"], [340, 420, "new"], [420, 500, "te"]],
                  "note": "known splice, then the end runs on: te_terminated · extended"},
                 {"label": "novel", "tx": [[10, 50, "gene"], [130, 170, "gene"], [360, 420, "new"], [420, 500, "te"]], "newj": [1],
                  "note": "new splice into a new last exon: te_terminated · novel"}]},
    "e2_extended_ini": {"aria": "TE first exon leaving at the GTF donor (extended) vs at a new donor (novel)",
        "genome": [[20, 130, "te", "TE"], [150, 220, "gene", "exon 1"], [320, 360, "gene", "exon 2"], [460, 530, "gene", "exon 3"]],
        "marks": [[150, "GTF start"], [220, "GTF"]],
        "rows": [{"label": "extended", "tx": [[60, 130, "te"], [130, 150, "new"], [150, 220, "gene"], [320, 360, "gene"], [460, 530, "gene"]],
                  "note": "leaves at the GTF donor: te_initiated · extended"},
                 {"label": "novel", "tx": [[60, 110, "te"], [320, 360, "gene"], [460, 530, "gene"]], "newj": [0],
                  "note": "leaves the TE at a new donor: te_initiated · novel"}]},
    "e3_one_vs_two": {"aria": "One gene-to-TE junction is te_terminated; both junctions of the TE exon make te_exonized",
        "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [250, 340, "te", "TE in intron"], [440, 480, "gene", "exon 3"]],
        "rows": [{"label": "one junction", "tx": [[10, 50, "gene"], [130, 170, "gene"], [265, 325, "te"]], "newj": [1],
                  "ghost": [[440, 480]], "note": "gene -> TE only: te_terminated (exon 3 not seen)"},
                 {"label": "both", "tx": [[10, 50, "gene"], [130, 170, "gene"], [265, 325, "te"], [440, 480, "gene"]], "newj": [1, 2],
                  "note": "in and back out within 500 bp, same gene: te_exonized"}]},
    "e4_partial_te": {"aria": "TE exon that is partly non-TE, or spans two TE copies, still pairs into te_exonized",
        "genome": [[10, 50, "gene", "exon 1"], [130, 170, "gene", "exon 2"], [240, 300, "te", "TE 1"], [300, 345, "te", "TE 2"], [450, 500, "gene", "exon 3"]],
        "rows": [{"label": "part not TE", "tx": [[10, 50, "gene"], [130, 170, "gene"], [255, 300, "te"], [300, 330, "new"], [450, 500, "gene"]], "newj": [1, 3],
                  "note": "enters TE 1, leaves from non-TE sequence: te_exonized"},
                 {"label": "two copies", "tx": [[10, 50, "gene"], [130, 170, "gene"], [255, 300, "te"], [300, 335, "te"], [450, 500, "gene"]], "newj": [1, 3],
                  "note": "enters TE 1, leaves from TE 2: te_exonized"}]},
    "e5_annotated_internal": {"aria": "Internal exon whose TE is already annotated exon sequence vs a TE adding new sequence",
        "genome": [[10, 50, "gene", "exon 1"], [140, 260, "gene", "exon 2 (holds a TE)"], [180, 230, "te"], [330, 380, "te", "TE in intron"], [460, 520, "gene", "exon 3"]],
        "marks": [[140, "GTF"], [260, "GTF"]],
        "rows": [{"label": "TE annotated", "tx": [[10, 50, "gene"], [140, 180, "gene"], [180, 230, "te"], [230, 260, "gene"], [460, 520, "gene"]],
                  "note": "TE already exon sequence, GTF splices: te_exonized · annotated"},
                 {"label": "TE new", "tx": [[10, 50, "gene"], [335, 375, "te"], [460, 520, "gene"]], "newj": [0, 1],
                  "ghost": [[140, 260]], "note": "intronic TE adds new sequence: te_exonized · novel (replaces exon 2)"}]},
    "e6_two_rows": {"aria": "One transcript with a retained intron holding a TE and a TE in the annotated 3' UTR gives two rows",
        "genome": [[10, 50, "gene", "exon 1"], [120, 160, "gene", "exon 2a"], [200, 250, "te", "TE a"], [290, 330, "gene", "exon 2b"], [410, 540, "gene"], [470, 520, "te", "last exon, TE b in its UTR"]],
        "rows": [{"label": "transcript", "tx": [[10, 50, "gene"], [120, 160, "gene"], [160, 200, "new"], [200, 250, "te"], [250, 290, "new"], [290, 330, "gene"], [410, 470, "gene"], [470, 520, "te"], [520, 540, "gene"]],
                  "note": ["row 1, TE a: te_intron_retained · novel", "row 2, TE b in the annotated 3' UTR: te_terminated · annotated"]}]},
    "e7_readthrough": {"aria": "Assembly calls one TE for two genes; only the nearest gene is kept",
        "genome": [[10, 50, "gene", "gene A"], [210, 250, "gene", "gene B"], [300, 340, "gene"], [430, 520, "te", "TE"]],
        "rows": [{"label": "gene B", "tx": [[210, 250, "gene"], [300, 340, "gene"], [445, 505, "te"]], "newj": [1],
                  "note": "B - TE: kept (nearest gene)"},
                 {"label": "read-through", "tx": [[10, 50, "gene"], [210, 250, "gene"], [300, 340, "gene"], [445, 505, "te"]], "newj": [0, 2],
                  "note": "A - TE, assembly only: left out; kept if a junction screen also finds it"}]},
    "e8_ambiguous": {"aria": "A chimeric-read breakpoint inside a gene exon that overlaps a TE",
        "genome": [[30, 110, "te", "TE 1"], [200, 330, "gene", "gene exon"], [290, 460, "te thin", "TE 2"]],
        "marks": [[310, "breakpoint"]],
        "rows": [{"label": "chimeric read", "tx": [[60, 110, "te"], [310, 360, "gene"]], "newj": [0],
                  "note": "acceptor in exon and TE 2: direction_ambiguous = yes, see acceptor_hits"}]},
    "e9_annotated_position": {"aria": "An annotated junction out of a TE in an internal exon is te_exonized, not te_initiated",
        "genome": [[10, 50, "gene", "exon 1"], [160, 290, "gene", "exon 2 (internal)"], [230, 290, "te"], [400, 450, "gene", "exon 3"]],
        "marks": [[290, "GTF"]],
        "rows": [{"label": "transcript", "tx": [[10, 50, "gene"], [160, 230, "gene"], [230, 290, "te"], [400, 450, "gene"]],
                  "note": "TE -> exon 3 is a GTF intron; exon 2 is internal: te_exonized · annotated"},
                 {"label": "if first exon", "tx": [[160, 230, "gene"], [230, 290, "te"], [400, 450, "gene"]],
                  "note": "the same junction from an annotated first exon: te_initiated · annotated"}]},
}

if __name__ == "__main__":
    for name, spec in F.items():
        with open(f"{name}.svg", "w") as fh:
            fh.write(fig(spec))
    with open("legend.svg", "w") as fh:
        fh.write(legend())
    import os
    os.makedirs("../chimera-edge-cases", exist_ok=True)
    for name, spec in E.items():
        with open(f"../chimera-edge-cases/{name}.svg", "w") as fh:
            fh.write(fig_rows(spec))
    print(f"wrote {len(F) + 1} + {len(E)} SVGs")
