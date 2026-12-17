"""Build output/HACKATHON_2Page_Summary.pdf, a two-page overview of the results.

All numbers come from output/results_data/*.json and the full report.
"""
from __future__ import annotations

import json
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
VIS = OUT / "visualisations"
DATA = OUT / "results_data"

TEXT_W = 180  # mm: letter width (216 mm) minus 18 mm margins each side
GREEN = HexColor("#2a5a3a")
LIGHT = HexColor("#f4f6f4")
GRID = HexColor("#c9cfc9")
NOTE_BG = HexColor("#eef4ef")
WARN_BG = HexColor("#fdf3e3")
WARN_EDGE = HexColor("#c9832b")

base = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=base["Title"], fontSize=20, leading=24, spaceAfter=2 * mm,
                            textColor=HexColor("#1a1a1a")),
    "sub": ParagraphStyle("sub", parent=base["Normal"], fontSize=10.5, leading=14, alignment=TA_CENTER,
                          textColor=HexColor("#555555"), spaceAfter=4 * mm),
    "h1": ParagraphStyle("h1", parent=base["Heading2"], fontSize=14, leading=17, textColor=GREEN,
                         spaceBefore=4 * mm, spaceAfter=2 * mm, keepWithNext=1),
    "h2": ParagraphStyle("h2", parent=base["Heading3"], fontSize=11, leading=14, textColor=GREEN,
                         spaceBefore=2.5 * mm, spaceAfter=1.5 * mm, keepWithNext=1),
    "body": ParagraphStyle("body", parent=base["Normal"], fontSize=9.8, leading=13.5, spaceAfter=2.2 * mm,
                           textColor=HexColor("#2b2b2b")),
    "bullet": ParagraphStyle("bullet", parent=base["Normal"], fontSize=9.8, leading=13.5, leftIndent=5 * mm,
                             bulletIndent=1 * mm, spaceAfter=1.2 * mm, textColor=HexColor("#2b2b2b")),
    "cell": ParagraphStyle("cell", parent=base["Normal"], fontSize=8.8, leading=11.2),
    "head": ParagraphStyle("head", parent=base["Normal"], fontSize=8.8, leading=11.2, textColor=white,
                           fontName="Helvetica-Bold"),
    "cap": ParagraphStyle("cap", parent=base["Normal"], fontSize=8.5, leading=11, textColor=HexColor("#555555"),
                          alignment=TA_CENTER, spaceAfter=3 * mm),
    "box": ParagraphStyle("box", parent=base["Normal"], fontSize=9.5, leading=13),
}


def P(text, style="body"):
    return Paragraph(text, S[style])


def B(text):
    return Paragraph(text, S["bullet"], bulletText="\u2022")


def table(rows, widths_mm):
    """Every cell is a Paragraph so long text wraps inside its column."""
    assert abs(sum(widths_mm) - TEXT_W) < 0.5, f"columns sum to {sum(widths_mm)} mm, not {TEXT_W}"
    data = [[Paragraph(str(c), S["head"]) for c in rows[0]]]
    data += [[Paragraph(str(c), S["cell"]) for c in r] for r in rows[1:]]
    t = Table(data, colWidths=[w * mm for w in widths_mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GREEN),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LIGHT]),
        ("GRID", (0, 0), (-1, -1), 0.4, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return [t, Spacer(1, 3 * mm)]


def box(title, text, bg=NOTE_BG, edge=GREEN):
    t = Table([[Paragraph(f"<b>{title}</b><br/>{text}", S["box"])]], colWidths=[TEXT_W * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 0.8, edge),
                           ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return [t, Spacer(1, 3 * mm)]


def figure(name, caption, width_mm=TEXT_W):
    path = VIS / name
    w, h = ImageReader(str(path)).getSize()
    width = width_mm * mm
    return [KeepTogether([Image(str(path), width=width, height=width * h / w), Spacer(1, 1.5 * mm),
                          P(caption, "cap")])]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(HexColor("#888888"))
    canvas.drawString(18 * mm, 10 * mm, "Microscopy Hackathon 3 \u00b7 Challenge 3.6 \u00b7 Autonomous TEM CNT characterisation")
    canvas.drawRightString(198 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build(path, story):
    doc = SimpleDocTemplate(str(path), pagesize=letter, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=15 * mm, bottomMargin=17 * mm)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


# ------------------------------------------------------------------ numbers
ms = json.load(open(DATA / "multiseed_eval.json"))
det = json.load(open(DATA / "detector_calibration.json"))
agg = ms["aggregates"]
seeds = ", ".join(str(s) for s in ms["seeds"])
prior_w1 = agg["prior"]["mean_w1_nm"]
post_w1 = agg["active_posterior"]["mean_w1_nm"]
cdf_w1 = agg["active_cdf"]["mean_w1_nm"]
cdf_lo, cdf_hi = ms["paired_activecdf_minus_prior"]["ci95_nm"]
rec = det["recall_by_diameter"]
bias = det["width_bias_by_diameter"]
recall_pct = 100 * det["overall_recall"]


# ------------------------------------------------------------------ 2-page summary
def summary_story():
    st = [
        P("Autonomous TEM Carbon Nanotube Characterisation", "title"),
        P("Microscopy Hackathon 3 \u00b7 Challenge 3.6 \u00b7 Dinesh Krishna Kumar, Sritej K", "sub"),
        P("The task", "h1"),
        P("Estimate each specimen's distribution of carbon-nanotube outer diameters with at most <b>12 camera "
          "frames</b> on the organisers' simulated transmission electron microscope (temtwin). Before imaging, the "
          "agent receives the reactor log: catalyst size, temperature, feed rate and growth time. The score is the "
          "Wasserstein-1 distance (W1) between estimated and true distributions, in nanometres; lower is better. "
          "All results are on the 25 public evaluation specimens, which come from different syntheses than the 33 "
          "training specimens."),
        P("Headline outcomes", "h1"),
    ]
    st += table([
        ["#", "Outcome", "Evidence"],
        ["1", "<b>The reactor log is the biggest win.</b> A prior built on the rule \u201cdiameter = 0.85 \u00d7 "
              "catalyst size\u201d cuts the error by three-quarters before a single frame is taken.",
         f"Mean W1 1.70 \u2192 <b>{prior_w1:.3f} nm</b> (\u221274%), zero instrument time. The rule holds to "
         "within 0.5% in all 58 public specimens."],
        ["2", "<b>With a weak prior, autonomous imaging helped.</b> Surveying, targeting and measuring beat both "
              "the prior and a fixed grid of zoomed-in fields.",
         "Mean W1 1.701 \u2192 <b>1.500 nm</b> (\u221212%), using 43% less instrument time than the fixed grid "
         "(20.9 s vs 36.8 s). Single seed."],
        ["3", "<b>With the strong prior, imaging adds no significant gain.</b> The best update method is "
              "slightly better on average, but the difference is within the noise.",
         f"3 seeds ({seeds}) \u00d7 25 specimens. Bayesian update {post_w1:.3f} vs prior {prior_w1:.3f} nm; "
         f"95% CI of the difference \u22120.074 to +0.025. Blended update is worse: {cdf_w1:.3f} nm "
         f"(CI +{cdf_lo:.3f} to +{cdf_hi:.3f})."],
        ["4", "<b>The detector is the bottleneck.</b> Too few tubes are found, and those found are biased "
              "towards wide tubes and read too narrow.",
         f"Recall {recall_pct:.1f}% (78 of 641 labelled tubes). Width error up to "
         f"{bias['6-100nm']['median_bias_nm']:.2f} nm. Median of 2 usable tubes per specimen; 71% of frames "
         "are surveys."],
    ], [8, 82, 90])
    st += figure("rec_06_multiseed.png",
                 "Outcome 3. Left: mean W1 with 95% bootstrap intervals over three seeds; the dashed line is the "
                 "prior. Right: mean W1 against instrument time for the imaging strategies.", width_mm=172)
    st += [PageBreak(), P("How the agent works", "h1")]
    st += table([
        ["Step", "What it does", "What happened in the live run (25 specimens, seed 19)"],
        ["1. Prior", "Predicts the full diameter distribution from the reactor log: a main log-normal "
                     "population at 0.85 \u00d7 catalyst, plus a double-wall population for thin tubes.",
         "No instrument time. Fitted on the 33 training specimens only."],
        ["2. Survey", "Low-magnification frame (3.3 nm per pixel); finds long, dark, line-like features.",
         "213 of 299 frames (71%) were surveys; about 6 in 10 found no target."],
        ["3. Target", "Shifts the beam onto a feature; picks one of three zoom settings "
                      "(0.12\u20130.24 nm per pixel) from the current estimate.",
         "86 targeted frames; 30 of them (35%) contained a measurable tube."],
        ["4. Measure", "Finds two parallel wall lines and converts their spacing to a diameter, with a "
                       "confidence score and a width correction.", "76 detections; 37 confident enough to use."],
        ["5. Update", "Combines the measured diameters with the prior and stops when the estimate settles.",
         "9 of 25 runs measured no tube and kept the prior."],
    ], [20, 86, 74])
    st += [
        P("Why imaging stopped helping", "h1"),
        P("With the weak prior, a handful of clearly measured wide tubes was enough to correct large errors "
          "(specimens S15 and S24). The strong prior leaves much smaller errors, mostly from hidden second "
          "populations and unusual spreads. Correcting those needs many unbiased measurements, but the agent gets "
          "about two per specimen, and its detector finds tubes over 6 nm about three times as often as tubes of "
          "4\u20136 nm. Luck in which tubes are found then outweighs the choice of strategy."),
        P("What we contribute", "h1"),
        B("A physically motivated reactor-log prior that removes about three-quarters of the error at no cost."),
        B("A complete autonomous survey \u2192 target \u2192 measure \u2192 update loop on the organisers' simulator, "
          "with no access to ground truth during runs."),
        B(f"An honest evaluation: three seeds \u00d7 25 held-out specimens \u00d7 four strategies, with bootstrap "
          "confidence intervals, so a lucky run cannot pass as an improvement."),
        B("A detector calibration against simulator ground truth (recall and width bias by tube size) and a "
          "frame-by-frame account of the 12-frame budget."),
        P("Next steps (untested)", "h1"),
        B("Weight each measured tube by 1 / (detection probability at its size) to undo the bias towards wide tubes. "
          "Offline, with the old prior, this lowered W1 from 1.500 to 1.444 nm (CI includes zero)."),
        B("Stop after repeated empty surveys, and image all three nominated targets instead of two."),
        B("A stronger detector: a full wall-and-fringe profile test, or a network trained on labelled simulator frames."),
        P("Deliverables", "h1"),
        P("Code and README: <b>github.com/sqldinosaur/3.6_ML4M_TEM_CNT</b> \u00b7 2-minute video: "
          "<b>output/CNT_3_6_video.mp4</b> \u00b7 full report (44 pages): <b>output/CNT_3_6_Full_Report.pdf</b> "
          "\u00b7 raw results: "
          "<b>output/results_data/</b> \u00b7 32 unit tests: <b>python3 -m pytest tests/ -q</b>."),
    ]
    return st


if __name__ == "__main__":
    build(OUT / "HACKATHON_2Page_Summary.pdf", summary_story())
    print("wrote", OUT / "HACKATHON_2Page_Summary.pdf")
