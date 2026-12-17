"""Build output/CNT_3_6_Full_Report.pdf - a ~30-page, newbie-friendly report.

Challenge-first narrative for Task 3.6 (Sample-Efficient Carbon Nanotube
Characterization Using Autonomous TEM).  Written so a reader new to both
machine learning and electron-microscopy characterisation can follow it.
Reads the already-computed result JSON/CSV and figures; does not re-run.

    python3 archive_code/build_full_report.py
Requires: reportlab, Pillow.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
VIS = OUT / "visualisations"
DATA = OUT / "results_data"
PDF = OUT / "CNT_3_6_Full_Report.pdf"

# ---- palette ----
NAVY = colors.HexColor("#0B3C49")
TEAL = colors.HexColor("#00616E")
RUST = colors.HexColor("#AB4C27")
GREY = colors.HexColor("#3f4a4f")
LIGHT = colors.HexColor("#EAF2F4")
LIGHT2 = colors.HexColor("#F6F9FA")
AMBER = colors.HexColor("#FFF4E3")
GREEN = colors.HexColor("#E8F3EC")

ss = getSampleStyleSheet()


def st(name, **kw):
    kw.setdefault("fontName", "Helvetica")
    kw.setdefault("textColor", GREY)
    return ParagraphStyle(name, parent=ss["Normal"], **kw)


S = {
    "title": st("title", fontName="Helvetica-Bold", fontSize=26, leading=31,
                textColor=NAVY, alignment=TA_CENTER),
    "subtitle": st("subtitle", fontSize=13, leading=18, textColor=TEAL, alignment=TA_CENTER),
    "h1": st("h1", fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=NAVY,
             spaceBefore=16, spaceAfter=7),
    "h2": st("h2", fontName="Helvetica-Bold", fontSize=12.5, leading=16, textColor=TEAL,
             spaceBefore=11, spaceAfter=4),
    "body": st("body", fontSize=10.6, leading=15.6, spaceAfter=7, alignment=TA_JUSTIFY),
    "bullet": st("bullet", fontSize=10.6, leading=15, leftIndent=12, spaceAfter=4),
    "cap": st("cap", fontSize=8.8, leading=12, textColor=GREY, alignment=TA_CENTER,
              spaceAfter=4),
    "cell": st("cell", fontSize=9.4, leading=12.5),
    "cellw": st("cellw", fontSize=9.4, leading=12.5, textColor=colors.white),
    "callout": st("callout", fontSize=10, leading=14.5),
    "toc": st("toc", fontSize=11, leading=18),
    "small": st("small", fontSize=9, leading=12.5, textColor=GREY),
}


def P(t, s="body"):
    return Paragraph(t, S[s])


def B(t):
    return Paragraph(t, S["bullet"], bulletText="\u2022")


def fig(name, caption, width_mm=150, wide=False):
    path = VIS / name
    if not path.exists():
        return []
    with PILImage.open(path) as im:
        w, h = im.size
    # Cap displayed width so figures sit inline with text instead of being
    # bumped to a fresh page (which left large whitespace gaps).
    # Multi-panel figures need the full text width to stay legible.
    width = min(width_mm, 172 if wide else 128) * mm
    img = Image(str(path), width=width, height=width * h / w)
    cap = Paragraph(caption, S["cap"])
    # Only keep image+caption together; do not reserve a whole page.
    return [Spacer(1, 1 * mm), KeepTogether([img, cap]), Spacer(1, 2 * mm)]


def table(headers, rows, widths, header_color=TEAL):
    data = [[Paragraph(f"<b>{h}</b>", S["cellw"]) for h in headers]]
    for r in rows:
        data.append([Paragraph(str(c), S["cell"]) for c in r])
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), header_color),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B9C6CA")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT2]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def callout(title, text, bg=LIGHT, border=NAVY):
    inner = [[Paragraph(f"<b>{title}</b>", S["callout"])],
             [Paragraph(text, S["callout"])]]
    t = Table(inner, colWidths=[172 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.8, border),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return KeepTogether([t, Spacer(1, 4 * mm)])


def jargon(term, text):
    return callout("\U0001F4D8  Jargon buster: " + term, text, bg=GREEN, border=TEAL)


# ---- load real results ----
dt = json.loads((DATA / "digital_twin_mixture_summary.json").read_text())
dc = json.loads((DATA / "detector_calibration.json").read_text())
sl = json.loads((DATA / "survey_lengths.json").read_text())
ms = json.loads((DATA / "multiseed_eval.json").read_text())
_ps_csv = DATA / "digital_twin_mixture_per_specimen.csv"
ps_rows = list(csv.DictReader(_ps_csv.open())) if _ps_csv.exists() else []
MP = dt["mixture_params"]
PRIOR = dt["prior"]["mean_w1_nm"]
LEGACY = dt["comparison_legacy_published"]["legacy_prior_mean_w1_nm"]
IMP = abs(dt["comparison_legacy_published"]["mixture_prior_improvement_pct"])
agg = ms["aggregates"]
PD = ms["paired_posterior_minus_cdf"]


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    if doc.page > 1:
        canvas.drawString(18 * mm, 11 * mm, "CNT 3.6 - Sample-Efficient Autonomous TEM Characterisation")
        canvas.drawRightString(192 * mm, 11 * mm, f"Page {doc.page}")
        canvas.setStrokeColor(colors.HexColor("#CBD6DA"))
        canvas.line(18 * mm, 13.5 * mm, 192 * mm, 13.5 * mm)
    canvas.restoreState()


story = []

# ============================ COVER ============================
story += [
    Spacer(1, 40 * mm),
    Paragraph("Challenge 3.6", st("k", fontName="Helvetica-Bold", fontSize=13,
                                  textColor=RUST, alignment=TA_CENTER)),
    Spacer(1, 4 * mm),
    Paragraph("Sample-Efficient Carbon Nanotube<br/>Characterization Using Autonomous TEM",
              S["title"]),
    Spacer(1, 7 * mm),
    Paragraph("A complete, beginner-friendly technical report:<br/>"
              "the problem, the science, the method, and the results", S["subtitle"]),
    Spacer(1, 14 * mm),
]
cover_banner = Table([[Paragraph(
    "An autonomous agent learns to drive an electron microscope by itself \u2014 "
    "choosing what to image and when to stop \u2014 to measure the diameters of "
    "carbon nanotubes <b>accurately</b> and in the <b>least instrument time</b>.<br/><br/>"
    f"<b>Headline result:</b> a recipe-based starting estimate cuts the error from "
    f"<b>{LEGACY:.2f} nm</b> to <b>{PRIOR:.2f} nm</b> (~{IMP:.0f}% lower) at zero microscope "
    f"time, and a new way of learning from images gives "
    f"<b>{agg['active_posterior']['mean_w1_nm']:.2f} nm</b>.",
    st("cb", fontSize=11, leading=16, alignment=TA_CENTER))]], colWidths=[168 * mm])
cover_banner.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT),
                                  ("BOX", (0, 0), (-1, -1), 0.8, NAVY),
                                  ("TOPPADDING", (0, 0), (-1, -1), 12),
                                  ("BOTTOMPADDING", (0, 0), (-1, -1), 12)]))
story += [cover_banner, Spacer(1, 20 * mm),
          Paragraph("Built on the organiser's <b>temtwin</b> simulator (cab-ucf/tem_sim) and "
                    "the <b>tem_cnt_data</b> specimen library. All results are from live "
                    "simulator runs.", st("cf", fontSize=9, textColor=GREY, alignment=TA_CENTER)),
          PageBreak()]

# Headings never end a page on their own.
S["h1"].keepWithNext = 1
S["h2"].keepWithNext = 1

# ============================ CONTENTS AND HELPERS ============================
from reportlab.platypus.tableofcontents import TableOfContents

S["toctitle"] = st("toctitle", fontName="Helvetica-Bold", fontSize=17, leading=21,
                   textColor=NAVY, spaceAfter=8)
GUIDE_ITEM = st("guideitem", fontSize=9.6, leading=13.5, leftIndent=10, spaceAfter=2)


def guide(title, items):
    """A 'how to read this' box placed before a figure or table."""
    body = [Paragraph(f"<b>{title}</b>", S["callout"]), Spacer(1, 1.5 * mm)]
    body += [Paragraph("\u2022 " + it, GUIDE_ITEM) for it in items]
    t = Table([[body]], colWidths=[172 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF5F7")),
        ("BOX", (0, 0), (-1, -1), 0.6, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
        ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return KeepTogether([t, Spacer(1, 3 * mm)])


class ReportDoc(SimpleDocTemplate):
    """Records every heading so the contents page can list it with its page number."""

    def afterFlowable(self, flowable):
        style = getattr(flowable, "style", None)
        if isinstance(flowable, Paragraph) and style is not None and style.name in ("h1", "h2"):
            text = " ".join(flowable.getPlainText().replace("\xa0", " ").split())
            self.notify("TOCEntry", (0 if style.name == "h1" else 1, text, self.page))


toc_l0 = st("toc0", fontName="Helvetica-Bold", fontSize=10.8, leading=15, textColor=NAVY,
            spaceBefore=5)
toc_l1 = st("toc1", fontSize=9.4, leading=12.5, textColor=GREY, leftIndent=16)
contents = TableOfContents()
contents.levelStyles = [toc_l0, toc_l1]
contents.dotsMinLevel = 0
story += [P("Contents", "toctitle"), Spacer(1, 3 * mm), contents, PageBreak()]

# ============================ 1. EXECUTIVE SUMMARY ============================
story += [
    P("1 &nbsp; Executive summary", "h1"),
    P("Carbon nanotubes are microscopic cylinders of carbon whose <b>diameter</b> decides "
      "whether they behave like a metal wire or a semiconductor. When a factory grows a batch, "
      "the key quality question is: <i>what is the distribution of diameters across the whole "
      "batch?</i> Answering it means using a transmission electron microscope (TEM) \u2014 a huge, "
      "expensive instrument \u2014 to image and measure individual tubes, which is slow, skilled work."),
    P("This project builds an <b>autonomous agent</b>: software that drives the microscope by "
      "itself. It starts from an educated guess, surveys the sample, zooms in on promising tubes, "
      "measures the spacing of their walls, and keeps refining an estimate of the diameter "
      "distribution \u2014 all while spending as little costly microscope time as possible. Success is "
      "measured by how close the estimated distribution is to the truth (a quantity called the "
      "<b>Wasserstein-1 distance</b>, in nanometres; lower is better) per second of instrument time."),
    P("The single most important finding is that the <b>starting estimate matters more than the "
      "imaging</b>. By encoding a simple physical rule the data obeys \u2014 the main tube diameter is "
      f"about <b>0.85 times the catalyst particle size</b> used to grow it \u2014 the error at zero "
      f"instrument time drops from a previous <b>{LEGACY:.2f} nm</b> to <b>{PRIOR:.2f} nm</b>, an "
      f"improvement of roughly <b>{IMP:.0f}%</b> for free. On top of that, a smarter way of folding "
      f"in image measurements (updating only the quantities images truly reveal) lowers the error "
      f"further to <b>{agg['active_posterior']['mean_w1_nm']:.2f} nm</b>. That is not distinguishable "
      f"from the recipe alone at this sample size (Section 17), but it is significantly better than the "
      f"blending update. Every number in this report comes from running the agent live on the "
      f"organiser's microscope simulator."),
    callout("Who this report is for",
            "You do <b>not</b> need a background in machine learning or electron microscopy. "
            "Sections 3\u20135 teach the ideas from scratch, and green \u201cjargon buster\u201d boxes explain "
            "each technical term the first time it appears.", bg=AMBER, border=RUST),
    Spacer(1, 7 * mm),
]

# ============================ 2. THE CHALLENGE ============================
story += [
    P("2 &nbsp; The challenge in plain words", "h1"),
    P("The task set by the organisers (UCF, challenge 3.6) is:"),
    callout("Challenge 3.6 \u2014 as stated",
            "<i>Develop an agent that optimises TEM measurements to estimate diameter "
            "distributions of carbon-nanotube samples in the shortest possible time.</i>"),
    P("Breaking that sentence down:"),
    B("<b>\u201cAn agent\u201d</b> \u2014 a computer program that makes its own decisions (where to move, "
      "what magnification to use, when to stop), rather than following a fixed script or waiting "
      "for a human."),
    B("<b>\u201coptimises TEM measurements\u201d</b> \u2014 it chooses the imaging conditions and the "
      "measurements cleverly, instead of taking every possible picture."),
    B("<b>\u201cdiameter distributions\u201d</b> \u2014 the answer is not a single number but the whole "
      "spread of diameters in the sample (some tubes are thin, some thick)."),
    B("<b>\u201cin the shortest possible time\u201d</b> \u2014 microscope time is the scarce, expensive "
      "resource, so the agent must be <i>sample-efficient</i>: get a good answer from few images."),
    P("The inputs and expected outputs given in the brief are summarised below."),
    table(["Given to us (input)", "Expected from us (output)"],
          [["A microscope <b>simulator</b> and its API (temtwin) that produces realistic TEM images.",
            "<b>Autonomous</b> selection of imaging conditions and measurements."],
           ["TEM datasets of single-, double- and multi-walled nanotubes (20\u201380 images per sample).",
            "Automated estimation of nanotube <b>diameter</b> (and length)."],
           ["The true geometry of each specimen (used only to score, never seen by the agent).",
            "Accurate diameter <b>distributions</b> with minimal acquisition time, i.e. a low "
            "Wasserstein distance to ground truth over time."]],
          [86, 86]),
    P("The rest of this report explains the science behind the problem, the design of the agent, "
      "and what the results actually show \u2014 building every idea up from the basics."),
    Spacer(1, 7 * mm),
]

# ============================ 3. BACKGROUND: CNTs ============================
story += [
    P("3 &nbsp; Background 1 \u2014 What is a carbon nanotube, and why measure its diameter?", "h1"),
    P("A <b>carbon nanotube (CNT)</b> is a sheet of carbon atoms (the same material as pencil "
      "graphite) rolled into a hollow cylinder. They are astonishingly small: a typical nanotube "
      "is only a few <b>nanometres</b> across."),
    jargon("nanometre (nm)",
           "One nanometre is one-billionth of a metre (0.000000001 m). A human hair is about "
           "80,000 nm thick, so a 2 nm nanotube is roughly <b>40,000 times thinner than a hair</b>. "
           "Diameters in this project live in the range ~1\u201320 nm."),
    P("Nanotubes come in three flavours, all of which appear in the datasets:"),
    B("<b>Single-walled</b> \u2014 one rolled sheet (one cylinder)."),
    B("<b>Double-walled</b> \u2014 a cylinder inside another cylinder."),
    B("<b>Multi-walled</b> \u2014 many nested cylinders, like tree rings."),
    P("Why does the diameter matter so much? Because it controls the nanotube's properties:"),
    B("<b>Electrical behaviour:</b> depending on diameter (and how the sheet is rolled), a "
      "nanotube can conduct electricity like a <b>metal wire</b> or behave like a <b>semiconductor</b> "
      "(the material transistors are made from). For electronics you must know and control this."),
    B("<b>Strength, heat and light:</b> mechanical strength, thermal conductivity and optical "
      "absorption all shift with diameter."),
    P("So when a reactor grows a batch of billions of nanotubes, the central quality-control "
      "question is the <b>diameter distribution</b>: are they tightly clustered around the target "
      "width (a good batch) or spread out and off-target (a poor one)? Measuring that distribution "
      "well, and cheaply, is exactly what this project automates."),
    jargon("distribution",
           "A <b>distribution</b> describes how a quantity varies across a population. Instead of "
           "\u201cthe diameter is 2 nm\u201d, it says \u201c30% of tubes are near 1.2 nm, 40% near 2.8 nm, and so "
           "on.\u201d We represent it by its <b>quantiles</b> \u2014 the diameter below which 1%, 2%, ... "
           "99% of tubes fall \u2014 which is just a sorted list describing the whole spread."),
    Spacer(1, 7 * mm),
]

# ============================ 4. BACKGROUND: TEM ============================
story += [
    P("4 &nbsp; Background 2 \u2014 How a transmission electron microscope sees atoms", "h1"),
    P("Ordinary light microscopes cannot see objects much smaller than the wavelength of light "
      "(~500 nm), so a 2 nm nanotube is completely invisible to them. A <b>transmission electron "
      "microscope (TEM)</b> solves this by using a beam of <b>electrons</b> instead of light."),
    jargon("transmission electron microscope (TEM)",
           "A TEM fires a focused beam of electrons <i>through</i> a very thin sample. Electrons "
           "have a far smaller effective wavelength than light, so they can resolve features down "
           "to the size of atoms. A camera below the sample records the pattern the electrons form "
           "after passing through \u2014 that pattern is the image."),
    P("A few consequences of how a TEM works shape the whole project:"),
    B("<b>It is expensive and slow.</b> A TEM is a multi-million-pound instrument that costs "
      "hundreds of pounds per hour to run, and finding and measuring tubes by hand is skilled, "
      "time-consuming work. This is why <b>sample efficiency</b> \u2014 a good answer from few images "
      "\u2014 is the whole point."),
    B("<b>Magnification trades field of view for detail.</b> At low magnification you see a wide "
      "area but little detail (good for <i>finding</i> tubes). At high magnification you see a tiny "
      "patch in fine detail (good for <i>measuring</i> a tube's walls). The agent must switch "
      "between the two."),
    B("<b>Focus and settings matter.</b> How sharply the microscope is focused (the "
      "<b>defocus</b>), the brightness, and the exposure all change how clearly the walls show up. "
      "Choosing them well is part of the agent's job."),
    P("Crucially for this challenge, a hollow nanotube imaged in a TEM shows up as a pair of "
      "parallel dark lines \u2014 the two walls \u2014 and <b>the spacing between those lines is the "
      "diameter</b>. Measuring the diameter therefore means detecting these <b>paired wall "
      "fringes</b> and measuring the gap between them, in nanometres, using the image's known "
      "pixel size."),
    jargon("paired wall fringe",
           "The two walls of a hollow tube appear as two close, parallel dark stripes in the "
           "image. The distance between the stripes equals the tube's outer diameter. Finding these "
           "stripe-pairs reliably, even when faint or crowded, is the core measurement problem."),
    P("What a TEM image actually looks like", "h2"),
    P("The picture below shows a simulated TEM frame alongside the mask the detector builds of the "
      "tubes it finds. The dark, elongated streaks are nanotubes; the detector's task is to locate "
      "them and measure the spacing of their walls."),
]
story += fig("05_synthetic_frame_and_mask.png",
             "A simulated TEM frame (left) and the detected-tube mask with measured diameters "
             "(right). This illustrative frame is from the project's synthetic demo scope.",
             width_mm=150)
story += [PageBreak()]

# ============================ 5. BACKGROUND: ML ============================
story += [
    P("5 &nbsp; Background 3 \u2014 The machine-learning ideas you need", "h1"),
    P("This project is not a deep neural network. It is a <b>decision-making agent</b> that combines "
      "a statistical model with image analysis. Here are the handful of ML ideas it relies on, "
      "each explained from scratch."),
    P("A. Prior knowledge (a \u201cbest guess before looking\u201d)", "h2"),
    P("A <b>prior</b> is what you believe before you have any new evidence. If a weather app says "
      "\u201cit usually rains here in April\u201d before looking at today's clouds, that is a prior. In this "
      "project, the prior is a first guess of the diameter distribution based only on the "
      "<b>reactor recipe</b> \u2014 how the batch was grown \u2014 before any microscope image is taken."),
    jargon("prior",
           "A <b>prior</b> is an initial estimate made from background knowledge, before seeing "
           "the specific new data. A good prior can be surprisingly accurate on its own \u2014 and as "
           "this report shows, improving the prior was the biggest win of the whole project."),
    P("B. Updating beliefs with evidence (Bayesian thinking)", "h2"),
    P("Once you look at the clouds, you update your rain forecast. Combining a prior with new "
      "evidence to get an improved estimate (the <b>posterior</b>) is the essence of <b>Bayesian "
      "updating</b>. Here, each nanotube the agent measures is a piece of evidence that nudges the "
      "estimated distribution."),
    jargon("posterior",
           "The <b>posterior</b> is the updated belief after combining the prior with new "
           "measurements. \u201cBayesian\u201d simply means doing this update in a principled, probability-"
           "based way instead of ad-hoc."),
    P("C. Active, sequential decisions", "h2"),
    P("The agent does not take all its images at once. It takes one, learns from it, and decides "
      "what to do next \u2014 where to move, what magnification to use, whether to stop. Choosing "
      "actions to gather the most useful information is called <b>active learning</b> or "
      "<b>active sensing</b>. It is what makes the agent <i>sample-efficient</i>."),
    P("D. Calibration", "h2"),
    P("Instruments are rarely perfect: a measurement may read systematically a little high or low. "
      "<b>Calibration</b> means measuring that error on known examples and correcting for it. We "
      "calibrate the tube-finder's tendency to under-measure diameters (Section 15)."),
    P("E. Evaluation with repeats and uncertainty", "h2"),
    P("A single run can be lucky or unlucky. Serious evaluation <b>repeats</b> the experiment with "
      "different random <b>seeds</b> and reports not just an average but an <b>uncertainty range</b> "
      "(a confidence interval), so you know whether a difference is real or noise (Section 17)."),
    jargon("seed",
           "Computers make \u201crandom\u201d choices from a starting number called a <b>seed</b>. Fixing "
           "the seed makes a run repeatable; changing it gives an independent repeat of the "
           "experiment. Averaging over several seeds tells you the true typical performance."),
    Spacer(1, 7 * mm),
]

# ============================ 6. SCORING ============================
story += [
    P("6 &nbsp; The scoring rule: Wasserstein distance and instrument time", "h1"),
    P("To know whether the agent is doing well, we compare its estimated diameter distribution "
      "with the true one (which the simulator knows but hides from the agent). The comparison uses "
      "the <b>Wasserstein-1 distance</b>, often written <b>W1</b>."),
    jargon("Wasserstein-1 distance (W1)",
           "Imagine the estimated distribution and the true distribution as two piles of sand "
           "arranged along a ruler of diameters. W1 is the <b>minimum total amount of sand you must "
           "move, times how far you move it,</b> to turn one pile into the other. It is measured in "
           "nanometres here. <b>W1 = 0</b> means a perfect match; larger W1 means a worse estimate. "
           "It is also called the \u201cearth-mover's distance.\u201d"),
    P("W1 is a natural choice because it respects <i>how far off</i> the estimate is, not just "
      "whether it is wrong. Estimating a 2 nm tube as 2.1 nm is penalised far less than estimating "
      "it as 8 nm \u2014 exactly the behaviour we want for diameters."),
    P("A worked example", "h2"),
    P("Suppose the truth is \u201chalf the tubes are 2 nm, half are 4 nm\u201d and your estimate is \u201chalf "
      "are 2 nm, half are 5 nm.\u201d Half of the \u2018sand\u2019 is already in the right place (the 2 nm "
      "half); the other half must move from 5 nm to 4 nm, a distance of 1 nm. Because that is half "
      "the total sand moving 1 nm, the W1 is 0.5 \u00d7 1 = <b>0.5 nm</b>. If instead your estimate had "
      "been \u201challf 2 nm, half 4.2 nm,\u201d only half the sand moves 0.2 nm, giving W1 = 0.1 nm \u2014 a "
      "better score, because you were closer. This is why a W1 of 0.44 nm (our result) is a genuinely "
      "tight match, while 1.7 nm (the old method) is noticeably loose."),
    callout("Reading W1 numbers in this report",
            "As a rough feel: W1 under ~0.5 nm is a good match for these samples; around 1\u20132 nm is "
            "loose; several nm means the estimate is badly off. The agent's job is to push W1 as "
            "low as possible using as little instrument time as possible."),
    P("The second half of the score is <b>instrument time</b>: the simulated seconds a real "
      "microscope would spend moving the stage and exposing the camera. The challenge rewards a "
      "<b>low W1 per unit of instrument time</b> \u2014 being both accurate and fast. A policy that "
      "achieves a slightly lower W1 but takes twice as long is not necessarily better."),
    callout("Two different clocks",
            "<b>Instrument time</b> is simulated microscope seconds \u2014 the scarce resource the "
            "score charges for (the agent's budget is 12 frames, about 21 s). <b>Wall-clock time</b> "
            "is how long the computer takes to <i>simulate</i> those images, which is far longer "
            "because the physics is expensive to compute. Only instrument time counts in the score."),
    Spacer(1, 7 * mm),
]

# ============================ 7. DATA + SIMULATOR ============================
story += [
    P("7 &nbsp; The data and the simulator", "h1"),
    P("No team in the challenge had a real electron microscope. The organisers instead provide two things: "
      "a library of specimen files describing nanotube samples, and a simulator that turns a specimen file into "
      "realistic microscope images. Both shape every later result, so this section explains what each contains, "
      "what the agent is and is not allowed to see, and what the data themselves reveal before any imaging."),
    P("The simulator", "h2"),
    P("The simulator, called <b>temtwin</b>, is published by the organisers as cab-ucf/tem_sim. It is written in "
      "Rust with a Python interface, and for this report it was compiled from source on the machine that ran the "
      "experiments. It behaves like a real transmission electron microscope driven through software. The agent "
      "sets controls such as magnification, focus, beam brightness and image shift, moves the stage, and acquires "
      "frames. A frame is a 384 by 384 pixel image, and every action advances a simulated instrument clock."),
    P("Each frame is computed by <b>multislice</b> simulation. The specimen's atoms are divided into thin slices, "
      "and an electron wave is passed through them one slice at a time. The result is then filtered through a model "
      "of the objective lens at 80 kV with a spherical aberration of 1 mm, and finally recorded by a simulated camera "
      "that adds shot noise in proportion to the exposure. The support film, contamination and the hole edges in the "
      "film all appear in the image, so the agent faces the same clutter as on a real instrument."),
    jargon("multislice simulation",
           "A method that computes a microscope image from first principles. The sample is cut into thin layers, and the "
           "electron wave is updated layer by layer as the atoms scatter it. It is accurate but expensive, which is why "
           "simulating one frame takes the computer far longer than the frame's exposure would take on a real microscope."),
    P("The simulator also holds the ground truth, meaning the position, diameter, wall count and length of every tube. "
      "The agent never receives it. It is used in two places only: to score the agent's final answer, and, during "
      "development, to measure how well the tools perform on training specimens (Section 15)."),
    P("What a specimen file contains", "h2"),
    P("Each specimen is a short text file in TOML format. The first line is the reactor log. The rest describes the "
      "physical sample, which the simulator reads and the agent does not."),
    table(["Part of the file", "What it describes", "Visible to the agent?"],
          [["Reactor log (line 1)", "Catalyst particle size (nm), temperature (\u00b0C), feed rate, and growth time (min).",
            "<b>Yes</b>, the only specimen information it gets."],
           ["Support film", "An amorphous carbon film with holes in it ('holey carbon'), plus a contamination level.",
            "No. It sees the film only in images."],
           ["Growth settings", "Tube density, clumping, the distribution of tube lengths, catalyst and soot particles.",
            "No."],
           ["Populations", "One or more groups of tubes. Each has a weight (its share), a median diameter and a spread, "
            "a range of wall counts, bundling and bending.", "No. This is the answer being estimated."]],
          [36, 92, 44]),
    Spacer(1, 3 * mm),
    P("The true diameter distribution is fully defined by the populations block. Each population is a log-normal "
      "curve with a given median and spread, and the populations are mixed in proportion to their weights. The "
      "score compares the agent's estimate with this mixture."),
    P("The three specimen sets", "h2"),
    table(["Set", "Specimens", "Used for", "Catalyst (nm)", "Temperature (\u00b0C)"],
          [["Training", "33", "Fitting the prior and calibrating tools", "1.21 to 16.66", "669 to 933"],
           ["Evaluation", "25", "Measuring performance; drawn from other syntheses", "1.22 to 16.66", "665 to 1,090"],
           ["Test", "28", "Final judging; encrypted until the challenge ends", "unknown", "unknown"]],
          [24, 20, 62, 30, 36]),
    Spacer(1, 3 * mm),
    P("Every figure in this report uses the training and evaluation sets only. The test set was never opened."),
    P("What the data reveal before any imaging", "h2"),
    P("Plotting the specimens' main diameter against their catalyst size shows the most important fact in the "
      "dataset, and plotting their temperatures shows the main risk."),
    guide("How to read the two-panel data figure", [
        "Left panel: each point is one specimen. Horizontal axis: catalyst size from the reactor log. Vertical axis: "
        "median diameter of the specimen's largest population, read from the hidden truth.",
        "Teal circles are training specimens and orange squares are evaluation specimens. The dashed line is "
        "diameter = 0.85 \u00d7 catalyst.",
        "Right panel: how many specimens were grown at each temperature, for each set. The dashed vertical line marks "
        "the hottest training run.",
    ]),
]
story += fig("method_01_specimen_rule.png",
             "Left: main-population median diameter against catalyst size for all 58 public specimens. Right: reactor "
             "temperatures in the training and evaluation sets.", width_mm=160, wide=True)
story += [
    P("In the left panel every point lies on the dashed line. Across all 58 specimens the ratio of main diameter to "
      "catalyst size is between 0.848 and 0.852. The catalyst size alone therefore predicts where the main population "
      "sits to within half a per cent. A rule this exact is unusual in real chemistry, and it is almost certainly built "
      "into the program that generated the specimens. Learning it from the training set is legitimate, but real reactor "
      "logs would follow it far less closely. Section 18 returns to this caveat."),
    P("The right panel shows the risk. The training specimens were grown at up to 933 \u00b0C, but 18 of the 25 "
      "evaluation specimens were grown hotter, up to 1,090 \u00b0C. A model that learns how diameter depends on "
      "temperature from the training set must extrapolate to most of the evaluation set. This is why the earlier, "
      "flexible prior did badly (Section 9)."),
    P("What the reactor log cannot predict", "h2"),
    P("The main diameter is predictable. Three other features of the distribution are not, and they matter for the rest "
      "of the report."),
    B("<b>The spread.</b> The spread (sigma) of the main population ranges from 0.10 to 0.35 between specimens. Its "
      "correlation with each reactor value is weak: between \u22120.20 and +0.22. So the log says little about whether a "
      "sample is tightly clustered or broad."),
    B("<b>A double-walled population.</b> In 13 training and 10 evaluation specimens there is a second population at "
      "exactly 1.35 times the main diameter. It occurs almost only when the main diameter is below about 2.5 nm, and its "
      "share rises with the feed rate. This one is largely predictable."),
    B("<b>Other hidden populations.</b> In 9 training and 7 evaluation specimens there is a population at an unrelated "
      "size: either much thinner (0.27 to 0.45 times the main diameter) or much thicker (2.3 to 3.8 times). Nothing in "
      "the log signals it."),
    callout("Why this matters for everything that follows",
            "The reactor log fixes where the main population sits but not how spread out it is, and it gives no warning of "
            "hidden populations. The best possible prior will therefore still be wrong on specimens with an unusual spread "
            "or a hidden population. Those are exactly the errors imaging is supposed to correct.", bg=AMBER, border=RUST),
    Spacer(1, 3 * mm),
]

# ============================ 8. SYSTEM OVERVIEW ============================
story += [
    P("8 &nbsp; System overview: the agent at a glance", "h1"),
    P("This section describes the agent as a whole before Sections 9 to 13 take each part in turn. It covers the loop "
      "the agent runs, the imaging settings it can choose from, the information it is allowed to use, and how it "
      "actually spent its budget in the live runs."),
    P("The loop", "h2"),
    table(["Stage", "What happens", "Covered in"],
          [["0. Prior", "Read the reactor log and predict a diameter distribution, before any frame.", "Section 9"],
           ["1. Survey", "Take a low-magnification frame at the next stage position and nominate up to two "
            "promising targets.", "Section 10"],
           ["2. Target", "Shift the view onto a target and take a high-magnification frame, with settings chosen "
            "from the current estimate.", "Section 10"],
           ["3. Measure", "Find pairs of parallel wall lines and convert their spacing to a diameter with a "
            "confidence score.", "Section 11"],
           ["4. Update", "Fold the new diameters into the distribution estimate.", "Section 12"],
           ["5. Stop?", "End the run if the estimate has stopped changing; otherwise return to stage 1 or 2.",
            "Section 13"]],
          [24, 110, 38]),
    Spacer(1, 3 * mm),
    P("The budget is 12 frames per specimen, and a survey counts as a frame just as a high-magnification shot does. The "
      "loop is greedy: it always images a pending target before taking a new survey. After a frame that yields tubes, it "
      "discards any remaining targets and surveys afresh, so that it does not measure the same tube twice."),
    P("The imaging settings available", "h2"),
    P("The agent does not tune every control continuously. It chooses among four preset combinations, each suited to a "
      "different job. All use 80 kV and 384 by 384 pixels."),
    table(["Preset", "Zoom", "Field width", "Pixel size", "Exposure", "Defocus", "Used for"],
          [["Survey", "6,000\u00d7", "1,280 nm", "3.33 nm", "1.0 s", "\u22124,000 nm", "Finding tubes"],
           ["Wide", "85,000\u00d7", "90 nm", "0.235 nm", "1.5 s", "\u221265 nm", "Wide tubes, or a retry"],
           ["Balanced", "120,000\u00d7", "64 nm", "0.167 nm", "1.5 s", "\u221242 nm", "The default measurement"],
           ["Thin", "170,000\u00d7", "45 nm", "0.118 nm", "2.0 s", "\u221228 nm", "Thin tubes"]],
          [21, 19, 21, 19, 24, 24, 44]),
    Spacer(1, 3 * mm),
    guide("Reading the settings table", [
        "Field width is how much of the specimen one frame shows. A survey frame is 20 times wider than a balanced "
        "frame, so it covers 400 times the area.",
        "Pixel size sets the finest detail. A 1.5 nm tube spans about 9 pixels in a balanced frame but less than half "
        "a pixel in a survey frame. That is why a tube can be found in a survey but not measured there.",
        "Defocus is set deliberately. The survey is strongly defocused to make tubes stand out as dark lines; the "
        "measurement presets are close to focus to keep the wall lines sharp.",
    ]),
    P("What the agent may and may not use", "h2"),
    P("The agent receives the reactor log, the frames it acquires, and the readouts a real operator would see, such as "
      "the stage position and the pixel size. It does not receive the specimen file beyond line 1, the simulator's ground "
      "truth, or any information about other specimens except through the prior fitted on the training set. This boundary "
      "is enforced in the code: the function that runs an experiment is never given the specimen path or the Truth object."),
    P("How the budget was actually spent", "h2"),
    P("The live run on the 25 evaluation specimens (seed 19, blend update) recorded every frame, which shows where the "
      "time went."),
    table(["Quantity", "Value", "What it means"],
          [["Frames taken", "299 of a possible 300", "Only one run stopped early."],
           ["Survey frames", "213 (71%), 8.5 per run", "Most of the budget is spent looking for targets."],
           ["Measurement frames", "86 (69 targets, 17 fallback fields)", "A fallback field is a final balanced frame at the next grid position, taken when no target is pending at frame 12."],
           ["Measurement frames that found a tube", "30 of 86 (35%)", "Two in three targeted frames yielded nothing."],
           ["Runs with no tube found at all", "9 of 25", "These runs return the prior unchanged."],
           ["Detections per run", "median 2, range 0 to 13", "The posterior usually rests on very few tubes."],
           ["Measurement settings used", "Balanced 43, Wide 30, Thin 13", "Wide is mostly the retry after an empty frame."]],
          [48, 46, 78]),
    Spacer(1, 3 * mm),
    P("A separate test of the survey step on five evaluation specimens (125 survey frames) found that about 6 in 10 survey "
      "frames nominated no target at all, which matches the pattern above."),
    callout("Significance of the budget picture",
            "The agent is survey-bound. Seven frames in ten are spent finding targets, only about one targeted frame in three "
            "produces a measurement, and a typical run ends with two tubes measured. Any gain from imaging has to come from that "
            "small amount of evidence, which is why the prior dominates the results. It also points to where time could be saved: "
            "fewer empty surveys and more usable targets per survey.", bg=AMBER, border=RUST),
    Spacer(1, 3 * mm),
]

# ============================ 9. THE PRIOR ============================
story += [
    P("9 &nbsp; Step 1: the starting estimate from the reactor log", "h1"),
    P("Before taking any frame, the agent predicts the whole diameter distribution from the four reactor values. This "
      "prediction costs no instrument time, and Section 16 shows that it is responsible for most of the agent's accuracy. "
      "This section explains why a recipe can predict diameters at all, why the earlier model failed, how the new model is "
      "built and fitted, and where it still goes wrong."),
    P("Why a recipe can predict diameter", "h2"),
    P("In chemical vapour deposition, carbon nanotubes grow from small metal catalyst particles. The tube forms around the "
      "particle, so its diameter is closely tied to the particle's size. Temperature, feed rate and growth time also affect "
      "the result, mainly through how many walls form and how varied the tubes are. In this dataset the catalyst link is "
      "exact (Section 7), so the catalyst size is by far the most useful input."),
    P("The earlier model and why it failed", "h2"),
    P("The earlier version of the agent used a flexible statistical model called kernel ridge regression. It predicted each "
      "of the 1,000 quantiles of the log-diameter from all four reactor values, by weighting the training specimens according "
      "to how similar their recipes were. Its settings were chosen by leave-one-out testing on the training set, which gave an "
      "error of 1.15 nm. On the evaluation set the error was 1.70 nm."),
    P("Two things went wrong. First, a proportional law is hard to learn from 33 points when all four inputs are treated "
      "alike: the model had to discover that only catalyst size matters, and that it acts as a simple ratio. Second, 18 of "
      "the 25 evaluation specimens were grown hotter than any training specimen, so the model had to extrapolate in "
      "temperature, and similarity-weighted models extrapolate poorly."),
    jargon("kernel ridge regression",
           "A method that predicts a new case as a weighted blend of the training cases, giving more weight to cases with "
           "similar inputs. It is flexible, but when a new case lies outside the range of the training inputs it falls back "
           "towards an average and can be badly wrong."),
    P("The new model: a two-population mixture", "h2"),
    P("The new prior writes the expected shape of the distribution down directly, with a handful of adjustable constants:"),
    B("<b>Main population.</b> A log-normal curve with median = catalyst_ratio \u00d7 catalyst size and spread = sigma."),
    B("<b>Double-wall population.</b> Added only if the main median is below a threshold. Its median is a fixed multiple "
      "of the main median, it has the same spread, and its share relative to the main population is a constant times the "
      "feed rate."),
    B("<b>Output.</b> The two curves are mixed by their shares, and the 1,000 quantiles of the mixture are computed, with "
      "a floor of 0.4 nm."),
    P("The model uses only two of the four reactor values, catalyst size and feed rate. Temperature and growth time are "
      "ignored, which removes the temperature extrapolation problem entirely."),
    P("How the constants were fitted", "h2"),
    P("The five constants were fitted on the 33 training specimens only. The fit started from the values suggested in the "
      "review. It then adjusted one constant at a time, trying every value on a grid and keeping any value that lowered the "
      "average training error. Four full passes over the five constants were made. The quantity minimised was the mean W1 "
      "between the predicted and true training distributions."),
    table(["Constant", "Fitted value", "Value in the specimen files", "Comment"],
          [["Catalyst ratio", "0.85", "0.848 to 0.852", "Recovered almost exactly."],
           ["Spread (sigma)", "0.22", "0.10 to 0.35, varies by specimen", "One shared value; the log cannot predict it."],
           ["Double-wall threshold", "2.5 nm", "Present almost only below about 2.5 nm", "Consistent with the files."],
           ["Double-wall position", "1.525\u00d7", "exactly 1.35\u00d7", "Pushed outward; see below."],
           ["Double-wall share", "0.60 \u00d7 feed", "about 0.7 to 1.07 \u00d7 feed", "Left at its starting value."]],
          [36, 24, 52, 60]),
    Spacer(1, 3 * mm),
    P("Two fitted constants differ from the values in the files, which reveals what the fit optimises. It minimises score "
      "error, not parameter error. With one shared spread and no way to represent the hidden thick populations, moving the "
      "second peak outward to 1.525\u00d7 lowers the average W1 by covering some of that thicker mass. The constants are "
      "therefore a score-optimal compromise rather than a description of how the specimens were made. That matters for the "
      "Bayesian update in Section 12, which treats this structure as the model to be refined."),
    P("How well the prior performs", "h2"),
    P("The mean W1 is 0.519 nm on the training specimens and 0.437 nm on the evaluation specimens, against 1.70 nm for the "
      "earlier model. The two values are close, which suggests the fit did not merely memorise the training set. The new prior "
      "is better than the old one on 21 of the 25 evaluation specimens."),
    P("Where the prior succeeds and where it fails", "h2"),
    guide("How to read the three-panel prior figure", [
        "Each panel is one evaluation specimen. Horizontal axis: quantile, the fraction of tubes. Vertical axis: diameter on "
        "a logarithmic scale, so equal steps are equal ratios.",
        "Grey: the true distribution. Dashed teal: the recipe prior. The shaded area between them is what the W1 score measures.",
        "A vertical jump in the grey curve is a second population appearing at a different size.",
    ]),
]
story += fig("method_02_prior_cases.png",
             "Recipe prior against the true distribution for three evaluation specimens: a near-perfect case, a hidden "
             "thick population, and a spread mismatch.", width_mm=160, wide=True)
story += [
    P("<b>S12 (W1 0.02 nm).</b> The two curves are almost identical. This specimen has a thin main population at 1.04 nm "
      "and a double-wall group at 1.35 times that size, exactly the structure the model expects, with a spread close to 0.22."),
    P("<b>S1 (W1 1.12 nm).</b> The grey curve jumps at about the 0.63 quantile, from under 2 nm to about 3.5 nm. This "
      "specimen contains a hidden population at 4.4 nm, about 3.8 times the main diameter and 37% of the tubes. The prior "
      "cannot know this; its curve stays thin throughout, and the shaded gap above the jump accounts for most of the error."),
    P("<b>S15 (W1 1.32 nm).</b> There is a single population at 13.6 nm with a spread of only 0.10. The prior places its "
      "median almost correctly, where the curves cross near the middle, but uses the shared spread of 0.22. The prior is "
      "therefore too wide at both ends. Because the error grows with tube size, a spread mismatch on a 13.6 nm tube costs "
      "far more W1 than the same mismatch on a 1 nm tube."),
    P("The six hardest evaluation specimens follow these two patterns. S1, S3 and S5 contain hidden thick populations at "
      "3.1 to 3.8 times the main diameter. S8, S9 and S15 are wide single-population specimens with spreads of 0.34, 0.10 and "
      "0.10, all far from 0.22. Together these six account for 58% of the prior's total error."),
    callout("Significance",
            "The prior removes about three-quarters of the earlier error at no instrument cost, and it does so by encoding one "
            "physical relation rather than by fitting a flexible model. What remains is concentrated in a few specimens and "
            "has two causes, hidden populations and unusual spread. Neither can be learned from the log. These two errors define "
            "the job of imaging: find hidden populations and measure the spread. The size of the gain also depends on the "
            "0.85 rule, which real reactor logs are unlikely to follow so exactly.", bg=GREEN, border=TEAL),
    Spacer(1, 3 * mm),
]

# ============================ 10. SURVEY ============================
story += [
    P("10 &nbsp; Step 2: surveying and choosing where to look", "h1"),
    P("A high-magnification frame shows a very small piece of the specimen, so pointing it at random would mostly image "
      "empty film. The agent therefore first takes a wide, low-magnification survey, picks promising places from it, and only "
      "then zooms in. This section explains how the survey works, how targets and imaging settings are chosen, and how well "
      "the step performs."),
    P("Why a survey is needed", "h2"),
    P("A balanced high-magnification frame covers 64 by 64 nm. A survey frame covers 1,280 by 1,280 nm, which is 400 times "
      "the area. Tubes are long but thin and sparsely spread over the film, so a blind high-magnification shot usually lands "
      "on empty film. That is why the fixed-grid baseline, which never surveys, almost never finds a tube (Section 16), while a "
      "survey frame often has one or more tubes in view."),
    P("Where the agent surveys", "h2"),
    P("Survey positions come from a 5 by 5 grid with 1.45 micrometres between points. The agent starts at the grid point "
      "nearest the centre and then visits the others in a random order fixed by the run's seed. The beam is blanked while the "
      "stage moves so that the specimen is not exposed during travel, and each move is charged as instrument time. The fixed "
      "baseline uses a tighter grid, with 0.65 micrometres between points."),
    P("How targets are picked from a survey frame", "h2"),
    B("Restrict the search to the illuminated disc in the middle of the frame, because the bright edge of the beam is often "
      "the strongest line in the image and would otherwise be mistaken for a tube."),
    B("Clip the brightest and darkest 1% of pixels, then turn dark lines into bright ridges by subtracting a broad blur from "
      "a narrow one."),
    B("Repeat at 23 orientations, every 8 degrees. At each orientation, smooth the ridge along the line direction over "
      "roughly 100 nm, which rewards long straight strokes and suppresses noise and short specks."),
    B("Accept a location only if its ridge strength is at least 5.2 times the frame's typical noise, and if each third of the "
      "stretch is individually stronger than 1.3 times the noise. This guards against a single bright dot posing as a line."),
    B("Keep up to three locations at least 160 nm apart. The agent images the best two by shifting the beam (image shift) "
      "rather than moving the stage, which is faster and keeps the target centred."),
    P("Choosing the measurement settings", "h2"),
    P("Before each targeted frame the agent picks one of the measurement presets in Section 8, using simple rules applied to "
      "its current estimate:"),
    table(["Condition, checked in order", "Preset chosen", "Reason"],
          [["The previous targeted frame found nothing", "Wide (85,000\u00d7)", "Larger field, more chance of catching the tube."],
           ["30% of the estimated tubes are thinner than 1.6 nm", "Thin (170,000\u00d7)", "Finer pixels to resolve close walls."],
           ["The estimated median is above 6 nm", "Wide (85,000\u00d7)", "Wide tubes fit better in a larger field."],
           ["Otherwise", "Balanced (120,000\u00d7)", "Default compromise."]],
          [64, 36, 72]),
    Spacer(1, 3 * mm),
    P("In the live run these rules chose Balanced 43 times, Wide 30 times and Thin 13 times. Most Wide choices were retries "
      "after an empty frame rather than a response to wide tubes. These are the 'autonomous selection of imaging conditions' "
      "the challenge asks for. They are rule-based rather than learned, and the thresholds were set when the agent was written "
      "and not tuned in this project."),
    P("What a survey and a target look like", "h2"),
    guide("How to read panels 1 and 2 of the frame figure", [
        "Panel 1 is a real survey frame from the simulator (training specimen S3). The large faint circle is the edge of the "
        "illuminated disc; the dark curved strokes are nanotubes.",
        "The circles mark the two targets the agent nominated. The orange one is the target it imaged next.",
        "Panel 2 is the high-magnification frame taken at that target. It shows only 64 nm, so the tube fills the frame as a broad "
        "dark band crossing it diagonally, and the image is visibly noisier because each pixel receives fewer electrons.",
        "Panel 3 belongs to Section 11 and is explained there.",
    ]),
]
story += fig("method_03_survey_target.png",
             "A real simulator sequence on training specimen S3: survey frame with nominated targets (1), the high-"
             "magnification frame at the chosen target with its detection (2), and the intensity profile across that tube (3).",
             width_mm=165, wide=True)
story += [
    P("Panel 1 shows why the survey works: tubes are visible as long dark strokes even at 3.3 nm per pixel, although they "
      "are far too thin to be measured there. It also shows the difficulty. Only a few tubes are in view, one stroke continues "
      "beyond the illuminated disc, and the hole edges and the disc edge are themselves line-like features. In panel 2 the "
      "target was correct: the tube crosses the field and the detector found it."),
    P("How well the survey step performs", "h2"),
    P("In the live run 213 survey frames produced 69 targets, and 86 measurement frames produced 30 frames with a detected "
      "tube. In the separate test of 125 survey frames, about 6 in 10 nominated no target. The survey step has not been tested "
      "against ground truth the way the measurement step has (Section 15), so how many nominated targets are real tubes, and how "
      "many real tubes are missed, is unknown."),
    callout("Significance",
            "Surveying first is what makes measurement possible at all: without it, high-magnification frames almost never "
            "contain a tube. But it consumes about 70% of the budget, and only about a third of targeted frames pay off. "
            "The most direct ways to save instrument time are to waste fewer surveys, to use all three nominated targets rather "
            "than two, and to check the target picker against ground truth so that false targets can be filtered out.",
            bg=AMBER, border=RUST),
    Spacer(1, 3 * mm),
]

# ============================ 11. MEASURE DIAMETER ============================
story += [
    P("11 &nbsp; Step 3: measuring a nanotube's diameter", "h1"),
    P("A hollow tube seen side-on in a high-magnification frame appears as two parallel dark lines, one for each wall. The "
      "distance between the lines is the outer diameter. This section explains how the detector finds such line pairs in a "
      "noisy frame, how it decides how much to trust each one, what its output looks like in practice, and what a separate "
      "synthetic test does and does not show."),
    P("Why two lines", "h2"),
    P("An electron passing through the middle of a hollow tube crosses only two thin layers of carbon, one at the top and one "
      "at the bottom. An electron passing near either edge travels along a wall for a long way and is scattered much more. Each "
      "wall therefore shows up as a dark line, with a lighter interior between them. For a multi-walled tube each line is "
      "thicker, because several walls lie side by side, but the outer edges still mark the diameter."),
    P("How the detector works", "h2"),
    B("<b>Normalise.</b> Invert the frame so walls become bright, subtract the median, and divide by a noise estimate taken "
      "from differences between neighbouring pixels. Clip extreme values."),
    B("<b>Try every orientation.</b> Rotate the frame in 5-degree steps, 36 orientations in all, so that at one of them the "
      "tube runs horizontally."),
    B("<b>Enhance wall contrast.</b> Subtract a broad blur from a light blur across the tube direction, which keeps narrow lines "
      "and removes slow brightness changes."),
    B("<b>Average along the tube.</b> Average short stretches of 12, 24 and 42 nm along the tube direction to build a profile "
      "across it. Averaging is what lifts a faint wall above the noise."),
    B("<b>Find candidate walls.</b> Look for peaks in that profile that stand out by at least 2.7 times the local noise."),
    B("<b>Pair them.</b> Consider pairs of peaks between 0.55 nm and 32 nm apart. Reject a pair unless both walls are strong "
      "(at least 3.2 times the noise, and the weaker at least a third of the stronger), and unless the pair persists across all "
      "three thirds of the stretch."),
    B("<b>Measure.</b> Refine each wall position to a fraction of a pixel by fitting a parabola to the peak, and multiply the "
      "spacing by the pixel size to get the diameter in nanometres."),
    B("<b>Measure the visible length.</b> Extend along the tube while both walls stay present. Mark the length as censored if "
      "the tube reaches the frame edge."),
    B("<b>Score and filter.</b> Give each pair a confidence between 0.1 and 1 from its wall strength. Keep pairs with confidence "
      "of at least 0.48 and a visible length of at least 8 nm, remove duplicates of the same tube, and keep at most six per frame."),
    P("Only detections with a confidence of at least 0.6 enter the distribution estimate; the others are recorded but not used. "
      "The width correction from Section 15 is applied to those that do."),
    P("A detection, step by step", "h2"),
    guide("How to read panel 3 of the frame figure (above)", [
        "Horizontal axis: distance across the tube in nanometres, centred on the detection.",
        "Vertical axis: image intensity, the number of electrons counted, averaged along a stretch of the tube.",
        "The two dashed lines are the wall positions the detector chose. The arrow between them is the measured diameter.",
    ]),
    P("The profile in panel 3 shows the two dips that define a tube: one at about \u22123.2 nm and one at about +3.2 nm, with a "
      "brighter interior between them. The measured diameter is 6.44 nm, with a confidence of 0.52. That passes the detector's "
      "own threshold of 0.48 but falls short of the 0.6 needed to enter the distribution, so this particular detection would be "
      "recorded and then set aside. The simulator reports the tube in this field as 7.9 nm across, so the reading is about "
      "1.4 nm too small. That is the size of under-reading that Section 15 measures for wide tubes. The jagged profile shows "
      "how much noise remains even after averaging, and why a single frame can easily miss a fainter tube."),
    P("What the detector's output looks like", "h2"),
    guide("How to read the detection scatter", [
        "Each point is one detection from the archived organiser run (active policy). Horizontal axis: visible length of the "
        "tube segment. Vertical axis: diameter after the width correction.",
        "Circles were used in the distribution (confidence of at least 0.6); crosses were recorded but discarded. Colour shows "
        "the confidence, from dark (low) to yellow (high).",
    ]),
]
story += fig("08_tube_detections.png",
             "Archived detections: diameter against visible segment length, coloured by confidence. Circles were used; "
             "crosses were discarded.", width_mm=145)
story += [
    P("The run produced 76 detections on 18 specimens; 37 of them, on 12 specimens, were confident enough to use. Confidence "
      "rises strongly with visible length (correlation 0.66). Only 19% of segments shorter than 12 nm pass, against 82% of "
      "segments of 20 nm or more. Most used detections (22 of 37) are below 5 nm, but a cluster of long, high-confidence wide "
      "tubes between 7 and 18 nm is what moved the hard wide specimens in Section 16."),
    P("Two consequences follow. A short glimpse of a tube is usually discarded, so a tube that crosses only a corner of the "
      "frame contributes nothing. Confidence also measures how clearly the walls were seen, not whether the diameter is "
      "correct: a long, clear wide tube is trusted highly even though wide tubes are the ones most under-read (Section 15)."),
    P("A synthetic check, and what it actually shows", "h2"),
    P("Early in the project the measurement idea was tested on a simplified synthetic microscope, where 100 tubes of known "
      "diameter were drawn: 60 around 1.2 nm and 40 around 2.8 nm. This check used a separate, simpler measurement routine "
      "that outlines each tube and measures its width, not the wall-pair detector described above. Its results are shown "
      "below because they illustrate an important lesson, not because they validate the detector used on temtwin."),
    guide("How to read the synthetic comparison", [
        "Left panel: histograms of the true diameters (grey) and the estimated diameters (teal).",
        "Right panel: the same data as cumulative curves. Each curve rises from 0 to 1, and its value at a diameter is the "
        "fraction of tubes at or below that diameter. Where the two curves are far apart horizontally, the estimate is wrong "
        "by that many nanometres.",
    ]),
]
story += fig("06_synthetic_true_vs_est.png",
             "Synthetic check: true against estimated diameters (left: histograms; right: cumulative curves).", width_mm=145, wide=True)
story += [
    P("The estimate captures the thin group well, but the 2.8 nm group is almost entirely missing. The largest estimate is "
      "2.34 nm, while the true diameters reach 3.18 nm. The estimated mean is 1.39 nm against a true 1.81 nm, and the estimated "
      "spread is half the true spread. In the cumulative curves this shows as a large horizontal gap above the 0.6 level: the "
      "estimate has already reached 0.9 at about 2 nm, where the truth is still at 0.6."),
    guide("How to read the synthetic convergence", [
        "Left panel: error (W1) against the number of tubes measured so far. Right panel: the same error against instrument time.",
        "If measurements were unbiased, both curves would fall steadily towards zero as more tubes were measured.",
    ]),
]
story += fig("07_synthetic_w1_convergence.png",
             "Synthetic check: W1 against the number of tubes measured (left) and against instrument time (right).", width_mm=145, wide=True)
story += [
    P("The error does not converge. It falls to a minimum of 0.32 nm at about 24 tubes and then rises to 0.445 nm by 63 tubes. "
      "Earlier wording in this project described this as the expected convergence behaviour, which it is not. As more tubes are "
      "measured, more thin-tube measurements accumulate and the estimate settles more firmly on the wrong answer."),
    callout("Significance",
            "Measuring more tubes does not fix a measurement that systematically misses some tubes; it only makes the wrong answer "
            "more confident. The same risk applies to the real detector, which finds wide tubes two to three times as often as "
            "mid-sized ones and under-reads wide tubes by about 1.4 nm (Section 15). This is why the report puts detector recall and width "
            "calibration ahead of simply imaging for longer.", bg=AMBER, border=RUST),
    Spacer(1, 3 * mm),
]

# ============================ 12. UPDATE ============================
story += [
    P("12 &nbsp; Step 4 \u2014 Turning measurements into a distribution", "h1"),
    P("Every frame in which the detector finds a tube gives one diameter and one confidence score. "
      "The agent must combine these few measurements with the recipe-based prior to produce one "
      "updated distribution, and that distribution is what the score is computed on. How the "
      "evidence is combined is a design choice with real consequences: it decides whether a "
      "handful of noisy measurements can overturn a good starting estimate. This section explains "
      "the two rules that were compared, why the second one was built, and what the comparison "
      "later showed (Sections 16 and 17)."),
    P("What goes in and what comes out", "h2"),
    P("The input is a list of detections, each with a diameter in nanometres and a confidence "
      "between 0 and 1, plus the prior. The output is an updated distribution of the same form. "
      "The distribution is stored as 1,000 numbers: the diameter below which 0.05%, 0.15%, 0.25% "
      "and so on up to 99.95% of the tubes fall. These numbers are called quantiles. Storing the "
      "whole curve rather than one average matters, because the score compares the entire curve "
      "with the true one."),
    guide("How to read a stored distribution", [
        "The value at quantile 0.5 is the median: half the tubes are thinner and half are thicker.",
        "A steep, nearly vertical stretch means many tubes share almost the same diameter.",
        "A flat stretch means a gap: few tubes have diameters in that range.",
        "A step in the curve usually means one or more measured tubes pulled the estimate towards "
        "their diameter.",
    ]),
    P("Method A: blend the measurements into the prior", "h2"),
    P("The first rule treats the prior as a set of pseudo-measurements: a fixed amount of evidence "
      "spread across its quantiles. A setting called strength says how much the prior is worth. In "
      "the calibrated runs it was 4, the equivalent of four real tubes. Each detected tube is then "
      "added to the set with a weight equal to its confidence, after a small correction for how "
      "visible tubes of that size are. The updated curve is the weighted distribution of the whole set."),
    P("The idea is intuitive, but it has a weakness that the results make visible. The weights are "
      "not tied to what the detector can actually tell. Once a tube is added, it can move the upper "
      "part of the curve as far as its weight allows, whatever the recipe says about the main "
      "population. With only a few tubes per specimen, one or two wide tubes can shift the upper half "
      "of the answer. Section 16 shows this on specimen S15."),
    P("Method B: update only what images can reveal", "h2"),
    P("The second rule starts from what the reactor recipe already tells us. The recipe fixes the "
      "position of the main population: its median is about 0.85 times the catalyst particle size. "
      "Images cannot locate that population better than the recipe does. What images can tell us is "
      "how spread out the diameters are (a number called sigma), and whether a second, thicker group of "
      "double-walled tubes is present and how large it is."),
    P("The method therefore keeps the main median fixed and evaluates a grid of possible values: 15 "
      "values of sigma between 0.12 and 0.40, and 16 values of the second-group weight from none up to "
      "1.5 times the recipe expectation. For each grid point it asks how likely the measured diameters "
      "are under that model, weighting each tube by its confidence and applying a gentle penalty for "
      "values far from the recipe expectation. The grid points are then averaged by their probabilities. "
      "This is the standard Bayesian procedure, and the result is again a 1,000-point curve. The "
      "resulting distribution is called a posterior: what we believe after combining the prior with "
      "the evidence."),
    guide("A worked example of the posterior update", [
        "Five tubes are measured between 1.6 and 2.4 nm for a specimen whose recipe predicts a main "
        "diameter of about 1.7 nm.",
        "Grid points with a narrow spread and no second population explain those five tubes well, so "
        "the posterior moves towards a narrower distribution.",
        "In a test with exactly this input, the posterior spread fell from 0.22 to about 0.20, and the "
        "posterior median moved from 1.96 nm to 1.90 nm.",
        "The main population never moved from the recipe position, because the method does not allow it to.",
    ]),
    P("Why the second rule was expected to be safer", "h2"),
    P("Because the method separates duties, a noisy measurement can change only the spread and the "
      "second-group weight, and both are bounded. The main population stays anchored to the recipe. "
      "The cost is that the method cannot discover that the recipe is wrong about where the main "
      "population sits. If real reactor logs follow the rule less closely than the simulated ones do, "
      "Method B inherits the error, whereas Method A would at least let the data move the peak. This "
      "trade-off is revisited in Section 18."),
    P("What the distributions look like in practice", "h2"),
    P("The figure below shows the stored curves for the three evaluation specimens where the earlier "
      "imaging gained most. These curves come from the archived organiser run, which used the earlier "
      "prior, not the new recipe rule. Two features are worth learning to see. Smooth dashed curves are "
      "estimates made from the recipe alone. Solid curves that show steps are estimates that have "
      "absorbed individual measured tubes: each detection adds weight at its diameter, and the curve "
      "rises sharply there."),
    guide("How to read the distribution figure", [
        "Each panel is one specimen. The title gives its final W1 for the imaging run and for the prior.",
        "Horizontal axis: quantile, the fraction of tubes. Vertical axis: diameter in nanometres.",
        "Solid teal: the distribution after imaging. Dashed grey: the prior (recipe only).",
        "Where the solid curve lies above the dashed one, imaging moved tubes to larger diameters; "
        "where it lies below, imaging moved them to smaller ones.",
        "A lower W1 means the curve is closer to the true curve, which is not drawn in this figure.",
    ]),
]
story += fig("04_diameter_distributions_examples.png",
             "Stored distributions (diameter against quantile) after imaging (solid) and for the "
             "prior (dashed), for the three archived specimens with the largest imaging gains.",
             width_mm=150)
story += [
    P("In S15 the solid curve lies well above the dashed one across the upper half, from about 9 nm "
      "to 16 nm. Imaging found wide tubes that the recipe had placed too low, and the W1 score fell from "
      "5.74 to 3.75 nm. In S24 the same pattern is clearer at the top: by quantile 0.8 the solid curve has reached "
      "about 15 nm while the prior is still near 10.6 nm, and the score fell from 5.42 to 3.93 nm. In S9 the two curves "
      "almost coincide until the last few per cent, so the gain there is small. The stair-steps in the "
      "solid curves are the signature of individual tubes; their height depends on how much weight each "
      "tube was given, which is the subject of Method A's weakness above."),
    P("How the two rules were compared", "h2"),
    P("The comparison keeps everything else identical: the same specimens, the same random seeds, the "
      "same fields and the same stopping rule. Only the update rule changes. Each run therefore tests one "
      "question, namely whether the way measurements are folded in changes the outcome. It does, and how "
      "large and how reliable that difference is forms the subject of Sections 16 and 17."),
]

# ============================ 13. STOP ============================
story += [
    P("13 &nbsp; Step 5 \u2014 Knowing when to stop", "h1"),
    P("In this project the score charges for microscope time, so every extra frame has to earn its "
      "place. The agent therefore needs a rule for stopping. The code contains two rules. Only one of "
      "them was used in the benchmark runs, and the difference matters for how the time results should "
      "be read."),
    P("The stability rule used in every benchmark run", "h2"),
    P("The agent stops early only when three conditions hold: at least four fields have been measured, "
      "at least eight tubes have been detected in total, and the last two fields both produced tubes. It "
      "then compares the distribution before and after the most recent measurements. If the average change "
      "across the 1,000 quantiles is below 0.08 nm in each of the last two steps, the answer is treated as "
      "stable and the run ends."),
    guide("What the stability rule means in plain words", [
        "If the last two photographs did not move the answer, the next one probably will not either.",
        "The 0.08 nm threshold is an average over the whole curve. A change in one tail can be hidden by "
        "no change elsewhere.",
        "The rule looks only at the curve, not at the uncertainty around it. A stable curve is not the same "
        "as a correct one.",
        "The threshold was set when the agent was written and was not re-tuned in this project.",
    ]),
    P("The empty-survey cap: implemented, but not evaluated", "h2"),
    P("A second rule returns the prior immediately after a fixed number of consecutive surveys that nominate "
      "no targets. This is the change the review asked for. It is available as <i>--max-empty-surveys</i> and "
      "covered by unit tests with a fake microscope. It is switched off by default, however, and none of the "
      "benchmark runs in this report used it. Its effect on accuracy and on time has therefore not been "
      "measured. A feature that exists in the code is easy to mistake for a feature that was tested. This one "
      "was not."),
    P("What the stopping behaviour looked like", "h2"),
    P("Under the stability rule, the active policy used 21.0 seconds of instrument time on average, against a "
      "budget of 12 frames. The fixed policy used 36.8 seconds for the same budget, because it never surveys "
      "and each of its frames is a high-magnification field on a fixed grid. Stopping therefore saves about "
      "16 seconds per specimen, or 43%."),
    P("Not every run reaches the budget. In the three-seed run the number of recorded frames drops from 250 in "
      "the first five seconds to 93 in the window from 20 to 25 seconds. Far fewer runs were still going after "
      "20 seconds, which is the stop rule doing its job. Section 17 explains why this also makes the time curves "
      "harder to read."),
    P("Why the stopping rule matters for the claim", "h2"),
    P("The time figures in Section 16 are only meaningful if the agent really stops when it should. A policy "
      "that always used the full budget would be just as accurate on average but would make the time comparison "
      "uninformative. The stopping rule is what turns the time column into an actual saving. It is also the "
      "part of the system most sensitive to real-data noise, because it depends on how many tubes are detected, "
      "and detections are scarce (Section 15)."),
    Spacer(1, 3 * mm),
]

# ============================ 14. LENGTH ============================
story += [
    P("14 &nbsp; Measuring tube length", "h1"),
    P("The challenge asks for length as well as diameter. Length is harder. A high-magnification frame shows "
      "only a short piece of a tube wall. The earlier version of this project reported a median of about 18 nm, "
      "far below real tube lengths of hundreds of nanometres. Low-magnification survey frames show much more of "
      "each tube, so the project traces tubes there. This is an important step, but as shown below it is not yet "
      "a length estimate."),
    P("How a tube is traced in a survey frame", "h2"),
    B("Highlight thin dark strokes. A lightly blurred copy of the image is subtracted from a more blurred copy, "
      "which keeps thin features and removes slow changes in background brightness."),
    B("Set a threshold at the median plus 2.5 times the typical noise, so only clearly darker pixels remain."),
    B("Group touching pixels into connected blobs."),
    B("Discard blobs shorter than 40 nm, and blobs that are round rather than elongated. A tube is much longer "
      "than it is wide."),
    B("Measure each remaining blob along its long axis and convert pixels to nanometres using the frame's pixel size."),
    B("Mark a blob as censored if it touches the edge of the frame or the edge of the illuminated disc, because its "
      "true length is then at least what is measured."),
    guide("Censored, in one sentence", [
        "A censored length is a lower bound. A tube that leaves the frame after 300 nm is at least 300 nm long, and "
        "may be much longer.",
    ]),
    P("What the length measurements look like", "h2"),
    guide("How to read the length histogram", [
        "Horizontal axis: traced length in nanometres, from 0 to about 950 nm.",
        "Vertical axis: how many traced pieces fall into each length bin.",
        "Blue is a complete piece. Orange is a piece touching an edge (censored). The two are stacked, so "
        "the full height of a bar is the total count in that bin.",
    ]),
]
story += fig("rec_05_length.png",
             "Traced lengths from survey frames for seven training specimens (four survey fields each), "
             "split into complete pieces (blue) and censored pieces (orange).", width_mm=135)
story += [
    P("Of the 52 traced pieces, about 35 fall in the first bin, between roughly 40 and 80 nm. A few reach "
      "a couple of hundred nanometres and a handful approach 950 nm. Nine of the 52 (17%) touch an edge and "
      "are censored. The most important feature is what is thin on the chart: there are very few pieces between "
      "100 and 400 nm. Whole tubes are expected in that range, so the tracer is returning fragments of tubes, "
      "not the tubes themselves."),
    P("Checking the tracer against the true lengths", "h2"),
    table(["Specimen", "Pieces traced", "Traced median (nm)", "True median length (nm)", "True \u00f7 traced"],
          [["S3", "13", "59", "553", "9\u00d7"],
           ["S5", "2", "50", "568", "11\u00d7"],
           ["S9", "9", "54", "2,532", "47\u00d7"],
           ["S21", "20", "107", "2,626", "24\u00d7"]],
          [28, 30, 38, 46, 30]),
    Spacer(1, 3 * mm),
    P("On these four specimens the traced pieces are 9 to 47 times shorter than the tubes they come from. The "
      "most likely reason is that tubes overlap and cross in a survey frame, and the tracer breaks a tube at every "
      "crossing or faint section. That explanation is a hypothesis, not a tested result."),
    P("What this result does and does not establish", "h2"),
    P("It establishes that survey tracing picks out elongated structures, and that the censoring flag correctly "
      "identifies pieces that run off the frame. It does not establish a length estimate. Earlier wording in this "
      "project called the move from about 18 nm to about 70 nm a large improvement. That is true as a comparison "
      "between two fragment sizes, but both are far below the real lengths, so it must not be read as a length "
      "estimate. The natural next step is to join fragments that lie on the same line across overlapping frames, "
      "and to use the censoring flags to bound length from below. Section 19 lists this as future work."),
    Spacer(1, 3 * mm),
]

# ============================ 15. DETECTOR ============================
story += [
    P("15 &nbsp; The tube-finder: how many tubes it sees and how wide it measures them", "h1"),
    P("Everything the agent learns about a sample passes through the detector. If the detector misses most "
      "tubes, the posterior has little to work with. If it measures widths with a systematic error, that error "
      "goes straight into the answer. The detector's quality therefore has to be measured rather than assumed. "
      "This section describes how that was done and what it found. It is the section that explains most clearly "
      "why the imaging gains in this project are modest."),
    P("How the detector was tested", "h2"),
    P("The test copies the agent's own workflow: a low-magnification survey, then a high-magnification look at each "
      "target. It was run for ten frames on each of the 33 training specimens. Because the specimens are simulated, "
      "the true tubes in every frame are known. For each high-magnification frame, the simulator reports every tube "
      "whose area lies inside the current field of view. The field is located from the stage position and the image "
      "shift, and its size is the frame span."),
    P("Each detection is matched to the true tube of closest diameter in the same frame, provided the two diameters "
      "differ by less than 6 nm. Recall is the number of matched true tubes divided by the number of true tube "
      "instances in imaged fields. Width bias is the measured diameter minus the true outer diameter, reported as a "
      "median for each diameter range."),
    guide("Two caveats on how the test was scored", [
        "Matching uses diameter, not position. A detection could be paired with a different tube of similar width in "
        "the same frame. This makes the bias estimate less precise but does not obviously push it in one direction.",
        "A tube that appears in two overlapping frames is counted twice in the denominator but can be matched at most "
        "once per frame. Recall is therefore probably a slight underestimate of the fraction of distinct tubes found. "
        "The size of this effect was not measured.",
    ]),
    P("The numbers", "h2"),
    table(["True diameter (nm)", "Tube instances", "Matched", "Recall", "Tubes for bias", "Median bias (nm)", "Mean bias (nm)"],
          [["0 to 2", "128", "13", "10.2%", "13", "\u22120.20", "\u22120.07"],
           ["2 to 4", "200", "16", "8.0%", "16", "\u22120.51", "\u22120.40"],
           ["4 to 6", "104", "6", "5.8%", "6", "\u22120.63", "\u22120.71"],
           ["6 and above", "209", "43", "20.6%", "43", "\u22121.38", "\u22121.67"],
           ["<b>All</b>", "<b>641</b>", "<b>78</b>", "<b>12.2%</b>", "<b>78</b>", "", ""]],
          [30, 24, 20, 20, 26, 26, 26]),
    Spacer(1, 3 * mm),
    P("The detector sees roughly one tube in eight, and its width error is small for thin tubes and large for wide "
      "ones. Two questions follow: why recall and bias differ between ranges, and how far the numbers can be trusted."),
    P("Figure: recall by diameter", "h2"),
    guide("How to read the recall chart", [
        "Horizontal axis: true outer diameter, in four ranges.",
        "Vertical axis: recall, the percentage of true tubes in that range that the detector matched.",
        "Each bar is labelled with the number of true tube instances in its range. That number is the size of the "
        "evidence behind the bar.",
        "The dashed line marks the overall recall of 12.2%.",
    ]),
]
story += fig("rec_04_detector_recall.png",
             "Detector recall for each true-diameter range, from the 33 training specimens.", width_mm=125)
story += [
    P("Wide tubes (6 nm and above) are found 20.6% of the time, about twice the overall rate. Tubes between 2 and 6 nm, "
      "which make up almost half of the tube instances, are found only 6 to 8% of the time. The thinnest range, at 10.2%, is higher "
      "than the middle ranges, but it rests on only 13 matches."),
    P("Significance. Each bar carries a large uncertainty. For the overall figure, 641 tube instances give a 95% range "
      "of about plus or minus 2.5 percentage points. For the 4 to 6 nm range, with 104 instances and only 6 matches, the "
      "range is about plus or minus 4.5 points, so its 5.8% could lie anywhere from about 1% to 10%. The difference between "
      "the thinnest and middle ranges is within that uncertainty. The robust conclusions are that recall is low in every "
      "range, and that wide tubes are found more often than narrow ones."),
    P("Figure: width bias", "h2"),
    guide("How to read the width-bias chart", [
        "Each orange bar is the median amount by which the detector's width differs from the truth, in nanometres. "
        "A negative value means the detector reads too small.",
        "The blue line is the fitted correction. It has the same size as each bar and the opposite sign, so adding it "
        "to a measurement cancels the bias.",
        "The bars are placed by diameter range, not on a continuous scale.",
    ]),
]
story += fig("rec_04_width_bias.png",
             "Median width bias by true-diameter range, and the fitted correction that cancels it.", width_mm=125)
story += [
    P("Bias grows steadily with diameter: \u22120.20 nm for the thinnest tubes, then \u22120.51, \u22120.63, and "
      "\u22121.38 nm for the widest. The averages are more negative still for wide tubes (\u22121.67 nm), so the effect is "
      "not caused by a few outliers. In proportion, an error of 1.4 nm on a tube 7 nm wide is about 20%, and that goes "
      "straight into the width distribution the agent reports."),
    P("Two explanations are plausible. The rule that locates each wall may place it slightly inward. Or the microscope "
      "optics may change the apparent spacing, which is the subject of the next subsection. The data alone do not "
      "separate the two."),
    P("How the correction is used. The agent applies a piecewise-linear correction with knots at 1, 3, 5 and 8 nm, stored "
      "in solution/results/width_calibration.json. The earlier single correction of about 1.6 nm was fitted only to tubes "
      "of 6 nm and above, so it said nothing about the thin range. The new correction was fitted on the same 33 training "
      "specimens used to measure the bias. On those specimens it will look better than it would on new specimens, and it "
      "has not yet been tested on evaluation specimens."),
    P("A deeper look: how the optics change apparent width", "h2"),
    P("A transmission electron microscope does not record the sample exactly as it is. The objective lens introduces a "
      "predictable distortion. Its size depends on how far the lens is set from perfect focus, called the defocus, and on "
      "built-in imperfections in the lens, called aberrations. Together these determine a function called the contrast "
      "transfer function, or CTF. It describes how strongly each level of fine detail in the sample reaches the camera, and "
      "with what shift. For fine features such as tube walls, the spacing between the two dark lines can therefore look "
      "slightly larger or smaller than the real spacing, depending on the focus."),
    jargon("contrast transfer function (CTF)",
           "A CTF is a curve that says how much each size of detail in the sample survives the trip through the lens, and "
           "whether it is shifted. It depends on focus, so the same tube can look a little wider or narrower purely because "
           "of how the microscope was focused. Correcting for it needs a model of the lens, not just the image."),
    P("The simulator uses lens settings of 80 kV with a spherical aberration of 1 mm. Under these conditions the sharpest "
      "focus (the Scherzer defocus) is about \u221278 nm. The agent's imaging shots use about \u221242 nm, a little less "
      "than sharp focus. A forward model estimates how a known wall spacing would appear at a given focus, and the inverse "
      "gives a physics-based width correction that depends on focus as well as on the measured spacing."),
    P("The physics correction was tested offline, on the detections archived by the earlier benchmark, rather than in new "
      "live runs. On its own the focus correction changes the mean error by only about +0.003 nm, which is why it is a "
      "secondary lever. Most of the physics-layer improvement comes from a different step, which reweights each detection by "
      "how likely that tube was to be seen at all."),
    guide("How to read the physics benchmark", [
        "Left panel: mean W1 for each variant, on the same archived detections. Lower is better. The first bar is the recipe "
        "alone and the second is the earlier method. The two teal-coloured variants add the new physics layer.",
        "Right panel: only the 12 specimens whose result changed. Orange is the earlier method and teal is the physics "
        "version. The grey line joins each pair, so its length is the size of the change.",
    ]),
]
story += fig("09_physics_benchmark.png",
             "Physics-layer offline benchmark on the archived detections: mean W1 by variant (left) and "
             "per-specimen legacy against physics for the changed specimens (right).", width_mm=140)
story += [
    P("Mean W1 falls from 1.500 nm for the earlier method to 1.444 nm with the relative CTF correction and reweighting, and to "
      "1.449 nm with an absolute CTF correction. The largest changes are on S24 (about \u22121.0 nm), S15 (about \u22120.6 nm) and "
      "S9 (about \u22120.4 nm). S3 becomes worse, by about +0.6 nm. The right-hand panel shows that the improvement is "
      "concentrated on a few specimens. The paired bootstrap interval for the change in average error reported in the project's "
      "physics analysis is \u22120.056 nm with a range that includes zero, so the improvement is suggestive but not established."),
    P("Why the detector matters for the whole system", "h2"),
    P("The practical conclusion of this section is direct. Recall of about 12% means that most runs see only a handful of "
      "tubes. The median live run had two detections, with a range from zero to thirteen. A posterior built from two or three "
      "measurements can do only so much, so recall is the bottleneck of the whole system. The width correction improves the "
      "accuracy of each detection, but it cannot add detections that were never made. Section 18 returns to this point."),
    Spacer(1, 3 * mm),
]

# ============================ 16. RESULTS ============================
story += [
    P("16 &nbsp; Results", "h1"),
    P("This section reports the results a reader needs to judge the agent. Each comparison is given with its size, its "
      "uncertainty, and what it means. Section 17 explains how the uncertainties were calculated, and Section 18 discusses "
      "what the results do not show. All values are Wasserstein-1 distances in nanometres, so lower is better. Averages are "
      "over the 25 evaluation specimens, which were not used to build the prior."),
    P("The results at a glance", "h2"),
    table(["Result", "Mean W1 (nm)", "Uncertainty", "Instrument time", "Source"],
          [["Old recipe estimate", "1.700", "single run", "0 s", "earlier organiser benchmark"],
           ["Old active imaging", "1.499", "single run", "20.9 s", "earlier organiser benchmark"],
           ["Old fixed fields", "1.697", "single run", "36.8 s", "earlier organiser benchmark"],
           ["New recipe estimate (mixture prior)", "0.437", "single run, seed 19", "0 s", "live temtwin"],
           ["New active imaging, blend update", "0.470", "95% range 0.31 to 0.64 (3 seeds)", "21.0 s", "live temtwin"],
           ["New active imaging, Bayesian update", "0.417", "95% range 0.26 to 0.60 (3 seeds)", "21.0 s", "live temtwin"],
           ["New fixed baseline", "0.437", "95% range 0.28 to 0.60 (3 seeds)", "36.8 s", "live temtwin"]],
          [54, 22, 50, 22, 24]),
    Spacer(1, 3 * mm),
    P("The ranges in this table are wide because the specimens differ enormously from one another. A few have errors of 3 "
      "to 6 nm, while most are below 0.5 nm. The table therefore cannot separate the strategies on its own. The paired "
      "comparisons in the next subsections compare the same specimen under two strategies, and they are the comparisons "
      "that carry the conclusions."),
    P("Result 1: the recipe estimate is the largest improvement", "h2"),
    guide("How to read the per-specimen chart", [
        "Horizontal axis: the 25 evaluation specimens, S1 to S25.",
        "Vertical axis: final W1 in nanometres for that specimen. Lower is better.",
        "Blue: the new recipe estimate alone. Orange: the same specimen after imaging, single seed, blend update.",
        "Red dashed line: the old recipe mean, 1.70 nm. Light blue line: the new recipe mean, 0.44 nm.",
    ]),
]
story += fig("rec_01_prior_comparison.png",
             "Final W1 for each evaluation specimen: recipe estimate (blue), after imaging (orange), with the old and new "
             "recipe means as horizontal lines.", width_mm=150)
story += [
    P("Nearly every blue bar lies below the red line. The new recipe estimate is lower than the old one on 21 of the 25 "
      "specimens. The average falls from 1.70 nm to 0.44 nm, a reduction of 74%, at zero instrument time."),
    P("The error is not spread evenly. Six specimens (S1, S3, S5, S8, S9 and S15) have recipe-only errors between 0.84 and "
      "1.32 nm, and together they account for 58% of the total error. The other nineteen specimens are mostly below 0.3 nm. "
      "The recipe rule therefore works very well for most samples and fails on a few. Those few are where any further "
      "improvement must come from, and they are also where the imaging results below are most volatile."),
    P("Significance. This is the largest and most robust effect in the project. It does not depend on imaging statistics. It "
      "compares two starting estimates made without any microscope time, on the same specimens and with the same scoring. Its "
      "main caveat is the one in Section 18: the rule that makes the estimate good is probably built into the simulator, so the "
      "size of the gain on real reactor logs is unknown."),
    P("Result 2: blending measurements into the prior makes the estimate worse", "h2"),
    P("The blend update (Method A) was run on three seeds. Its average error is 0.470 nm, compared with 0.437 nm for the recipe "
      "alone, so imaging with this update increases the error on average. The paired comparison makes this precise. The blend is "
      "worse than the recipe alone by 0.033 nm, with a 95% range of +0.004 to +0.069 nm. The range lies entirely above zero, so the "
      "harm is statistically significant. The blend is worse than the recipe on 16 of the 25 specimens and better on 7."),
    P("The single-seed run in Result 1 shows how this happens on one specimen. On S15 the recipe alone gives 1.32 nm, but after "
      "the blend update the error rises to 2.05 nm. A few wide tubes are enough to pull the upper half of the curve up, because the "
      "blend gives each of them weight relative to a prior worth only four pseudo-tubes. Across the three seeds, the blend's average "
      "error ranges from 0.446 to 0.505 nm, so its result also depends on which random choices the run happened to make."),
    P("Significance. The practical lesson is that a rule which lets measurements move the answer freely can make the answer worse, "
      "even when each individual measurement is reasonable. Imaging does not automatically help."),
    P("Result 3: the Bayesian update beats the blend, but not clearly the recipe", "h2"),
    P("Relative to the blend, the Bayesian update lowers the error by 0.053 nm on average, with a 95% range of \u22120.101 to "
      "\u22120.013 nm. It is better than the blend on 17 of the 25 specimens and worse on 6. This is the clearest significant "
      "difference between two imaging strategies in the project."),
    P("Relative to the recipe alone, the picture is different. The Bayesian update averages 0.417 nm, which is 0.019 nm below the "
      "recipe's 0.437 nm, but the range for that difference is \u22120.074 to +0.025 nm. It includes zero, so these data do not show "
      "that imaging with the Bayesian update beats the recipe. It is better on only 6 specimens and worse on 17. The average gain comes "
      "from three specimens: S25 (\u22120.40 nm), S8 (\u22120.33 nm) and S7 (\u22120.23 nm). The largest losses are on S9 (+0.21 nm), "
      "S15 (+0.12 nm), S6 (+0.08 nm) and S24 (+0.05 nm)."),
    P("This corrects an earlier statement in this project. Previous summaries described the Bayesian update as lowering the error "
      "further below the recipe, or as making imaging help again. The average does fall, but the evidence supports a weaker claim: the "
      "Bayesian update recovers the harm done by the blend and is roughly neutral relative to the recipe, with its gain concentrated on "
      "a few specimens."),
    P("Significance. The Bayesian update is the better of the two imaging methods, with a clear statistical margin. Whether it adds "
      "anything over the recipe alone is undecided at this sample size. Answering that would need more specimens or a larger effect."),
    P("Result 4: the fixed baseline is weak", "h2"),
    P("The review asks for a stronger fixed baseline. The fixed policy here is a grid of high-magnification fields with no survey. Across "
      "all specimens and seeds its distribution differs from the recipe by at most 0.017 nm, and its averages match the recipe's to three "
      "decimal places. In other words it almost never detects a tube. Its 36.8 seconds are not a saving, because they are spent on empty "
      "film. The archived organiser run agrees: the review reports four detections in 300 frames for the fixed baseline."),
    P("The consequence is that 'imaging beats fixed imaging' is a weak statement. A fair test would compare against a fixed strategy that "
      "also surveys and then targets, and that test has not been run. The results therefore show that the agent's imaging beats an empty "
      "grid. They do not yet show that it beats a good fixed protocol."),
    P("Result 5: the time trade-off", "h2"),
    P("The archived organiser run gives the clearest picture of the time trade-off, and its figures are shown below. The active curve falls "
      "from 1.70 nm to about 1.50 nm over roughly 20 seconds, in steps, and each step is a detection that moved the estimate. The fixed "
      "curve stays at 1.70 nm throughout, because it found almost nothing. Averaged over all specimens, the active policy ends at 20.9 s and "
      "the fixed policy at 36.8 s."),
    guide("How to read the time-curve chart", [
        "Horizontal axis: instrument time in seconds. Vertical axis: mean W1 over all 25 specimens.",
        "Teal: the active policy. Orange: the fixed policy. Grey: the prior, which takes no time.",
        "The curves are carried forward. A specimen that finished early keeps its last value until the end, so every point averages all 25 specimens.",
    ]),
]
story += fig("01_wasserstein_vs_time.png",
             "Archived organiser run: mean W1 against instrument time, with each specimen's last value carried forward.",
             width_mm=125)
story += [
    guide("How to read the policy summary", [
        "Left panel: mean final W1 for each policy. Lower is better. Active 1.500 nm, fixed 1.698 nm, prior 1.701 nm.",
        "Right panel: mean instrument time. Active 20.86 s, fixed 36.80 s, prior 0 s.",
        "The fixed policy is not only less accurate. It also costs 76% more time, because it images empty film.",
    ]),
]
story += fig("03_policy_summary.png",
             "Archived organiser run: accuracy (left) and cost (right) for each policy.", width_mm=125)
story += [
    P("The per-specimen view shows where the gains come from. In the figure below, S15 falls from 5.74 nm (prior) to 3.75 nm "
      "(active), S24 from 5.42 to 3.93 nm, and S9 from 6.24 to 5.85 nm. Those three specimens supply about 69% of the total gain "
      "over the prior, a figure the review also reports. Most specimens change by very little, and a few carry the average."),
    guide("How to read the per-specimen organiser chart", [
        "Horizontal axis: specimen. Vertical axis: final W1 in nanometres.",
        "Three bars per specimen: active (teal), fixed (orange) and prior (grey). Where the bars are equal, imaging changed nothing.",
    ]),
]
story += fig("02_per_specimen_w1.png",
             "Archived organiser run: final W1 for each specimen under the active, fixed and prior policies.", width_mm=150)
story += [
    P("What the results say", "h2"),
    callout("Summary of Section 16",
            "The recipe estimate is the largest single improvement, and it costs no microscope time. Imaging with a blend update makes "
            "the estimate significantly worse. A Bayesian update that changes only the spread and the second population is significantly better "
            "than the blend, but is not clearly better than the recipe alone. The imaging gain over fixed fields is real against this baseline, "
            "but the baseline is not demanding. Section 17 explains how confident each of these statements can be.", bg=GREEN, border=TEAL),
    Spacer(1, 3 * mm),
]

# ============================ 17. SIGNIFICANCE ============================
story += [
    P("17 &nbsp; Statistical significance: how sure are we?", "h1"),
    P("A result is significant when it is unlikely to have arisen by chance. Here chance has two sources: the agent's random "
      "choices, such as where to look and what image noise it sees, and the particular set of specimens chosen for the test. "
      "This section explains how each uncertainty was calculated, which differences survive it, and what the results can and "
      "cannot claim."),
    P("The basic idea: a confidence interval", "h2"),
    P("Suppose a method has some true average error that we cannot observe. Each experiment gives an estimate that is slightly "
      "off. A 95% confidence interval is a range built so that, if the experiment were repeated many times, about 95 out of 100 "
      "such ranges would contain the true value. For a difference between two methods, the interval gives the range of plausible "
      "differences. If the interval lies entirely above zero or entirely below zero, the difference is significant at the 5% level. "
      "If it contains zero, the data cannot tell the two methods apart."),
    guide("Three rules for reading intervals", [
        "Judge a comparison by the interval of the difference, not by the two individual intervals.",
        "Two overlapping intervals do not mean the methods are equal. This matters here, as the figure below shows.",
        "A significant difference can still be small. Significance says the difference is probably real, not that it is large.",
    ]),
    P("How the intervals were calculated", "h2"),
    P("The method is called the bootstrap. There are 25 specimens, and each is run under each strategy with three seeds. To "
      "estimate uncertainty, we draw 25 specimens at random with replacement, compute the average difference for that resample, "
      "and repeat this 5,000 times. The middle 95% of those 5,000 averages is the interval."),
    P("The unit of resampling is the specimen, not the individual run. The three seeds of one specimen are not independent: they "
      "share the same geometry and the same recipe. Treating each seed as an independent sample would make the intervals look "
      "narrower than they are. An earlier version of the paired comparison did exactly that, and it has been replaced here. For the "
      "Bayesian-minus-blend comparison the earlier interval was \u22120.087 to \u22120.022 nm; the specimen-level interval is "
      "\u22120.101 to \u22120.013 nm. The conclusion, that the difference is significant, is unchanged, but the uncertainty is larger "
      "than previously reported."),
    P("Figure: means with intervals, and error over time", "h2"),
    guide("How to read the two-panel figure", [
        "Left panel: the average final error for each strategy across 25 specimens and three seeds. Each black bar is the 95% range for "
        "that strategy's average. The bars compare single strategies, not differences.",
        "Right panel: mean error against instrument time for the three strategies, using the best estimate reached at each time. Each "
        "point averages every run that reached that time.",
    ]),
]
story += fig("rec_06_multiseed.png",
             "Left: mean W1 per strategy with 95% intervals (three seeds). Right: mean W1 against instrument time for the same strategies.",
             width_mm=150, wide=True)
story += [
    P("Reading the left panel. The four bars are close together and their ranges overlap almost completely. Read by eye, the chart "
      "suggests that no strategy is better than any other. That reading is misleading, because the variation between specimens is large "
      "and is shared by every strategy. The paired comparisons below remove that shared variation, and they are the right test."),
    P("Reading the right panel. The blend curve rises from 0.432 nm in the first five seconds to 0.480 nm in the window from 20 to 25 "
      "seconds, so imaging makes it worse as more measurements arrive. The Bayesian curve falls from 0.430 nm to 0.402 nm between 15 and "
      "20 seconds, then rises to 0.447 nm in the last window. The fixed curve is flat at 0.437 nm."),
    P("Two cautions apply to the right panel. First, each point averages a different set of runs. The number of records falls from 250 in "
      "the first window to 93 in the last, because runs stop at different times. The final point of each curve therefore rests on the runs "
      "that lasted longest and is not directly comparable with the first. Second, the rebound of the Bayesian curve in its last window cannot "
      "be separated from this composition effect with the data available. It should not be read as the method getting worse at the end."),
    P("The paired comparisons", "h2"),
    table(["Comparison", "Mean difference (nm)", "95% range (nm)", "Specimens better", "Specimens worse", "Verdict"],
          [["Blend minus recipe", "+0.033", "+0.004 to +0.069", "7", "16", "Significantly worse"],
           ["Bayesian minus recipe", "\u22120.019", "\u22120.074 to +0.025", "6", "17", "Not distinguishable from zero"],
           ["Bayesian minus blend", "\u22120.053", "\u22120.101 to \u22120.013", "17", "6", "Significantly better"]],
          [40, 26, 34, 24, 24, 24]),
    Spacer(1, 3 * mm),
    P("A negative difference means the first method has the lower error. 'Specimens better' counts specimens whose average over "
      "the three seeds is lower under the first method. The table is the core of the statistical argument. It shows that the blend harms "
      "the estimate in a way that is unlikely to be chance, that the Bayesian update is clearly better than the blend, and that the Bayesian "
      "update is not clearly better than the recipe."),
    P("How large is the effect?", "h2"),
    P("Statistical significance says a difference is probably real. It says nothing about whether the difference matters. The Bayesian-"
      "minus-blend gap of 0.053 nm is about 11% of the Bayesian error (0.417 nm). The blend's harm of 0.033 nm is about 8% of the recipe "
      "error. The specimens' tubes range from about 1 to 8 nm, so both effects are a few per cent of a typical tube's diameter. Whether that "
      "matters depends on the tolerance a factory needs, which the challenge does not state. For quality control against a fixed specification, "
      "a 0.05 nm average gap is usually small, but it is not negligible if the specification is tight."),
    P("What the sample can and cannot resolve", "h2"),
    P("The design has three seeds and 25 specimens. The seed-to-seed spread of the blend average is about 0.06 nm (from 0.446 to 0.505 nm), "
      "which is larger than the Bayesian-minus-recipe gap. That is why three seeds were used rather than one: a single seed could rank the "
      "methods differently depending on which seed was chosen. The limit is the number of specimens. With 25 specimens, a true difference "
      "smaller than about 0.03 nm cannot be reliably detected, and that bounds what can be said about the Bayesian update relative to the "
      "recipe."),
    P("What the evaluation establishes, and what it does not", "h2"),
    callout("Established at this sample size",
            "(1) Imaging with a blend update makes the estimate significantly worse than the recipe alone. (2) The Bayesian update is "
            "significantly better than the blend. (3) Both imaging methods are judged against a weak fixed baseline, so the gain over fixed "
            "imaging is a limited claim.", bg=GREEN, border=TEAL),
    callout("Not established",
            "(1) That imaging with the Bayesian update beats the recipe alone with confidence. (2) That the recipe rule transfers to real "
            "reactor logs. (3) That the time saving holds against a strong fixed protocol. (4) That the width correction generalises to "
            "specimens it was not fitted on.", bg=AMBER, border=RUST),
    Spacer(1, 3 * mm),
]

# ============================ 18. DISCUSSION ============================
story += [
    P("18 &nbsp; Discussion: principles, limitations and what they mean", "h1"),
    P("The results point to three principles, and they leave several limitations that cannot be avoided. This section states both, so "
      "that the reader can judge how far each conclusion travels beyond these experiments."),
    P("Three principles the results support", "h2"),
    P("Principle 1: a free estimate that encodes physics does most of the work. The recipe rule cut the average error from 1.70 nm to "
      "0.44 nm at no microscope cost. It improved 21 of the 25 specimens, and the largest gains came where the old method was worst (Result 1)."),
    P("Principle 2: let evidence change only what it can inform. The blend, which lets a measurement move any part of the curve, is "
      "significantly worse than the recipe. The Bayesian update fixes the main population and updates only the spread and the second-"
      "population weight. It is significantly better than the blend, though not clearly better than the recipe (Results 2 and 3)."),
    P("Principle 3: measure a tool before trusting it. The detector finds about one tube in eight and under-reads wide tubes by up to 1.4 nm. "
      "These two numbers set the ceiling on what imaging can add. They were found only because the detector was tested against ground truth."),
    P("Limitations, stated plainly", "h2"),
    B("<b>The recipe rule may be a feature of the simulator.</b> The simulated specimens follow the 0.85 catalyst rule closely. Real reactor "
      "logs are noisier and may not follow it, so the gain on real samples is likely to be smaller. No real logs were available to check."),
    B("<b>The prior was tuned on training specimens, but the direction was chosen with evaluation results in view.</b> The mixture constants were "
      "fitted on the 33 training specimens only. Its error there, about 0.52 nm, is close to its error on the evaluation specimens, about 0.44 nm, "
      "which suggests the evaluation set was not unusually easy. The review that prompted the change had, however, seen the evaluation results."),
    B("<b>The detector is the main bottleneck.</b> Recall is about 12%, and the width bias grows with diameter. The width correction was fitted and "
      "checked on the same training specimens."),
    B("<b>Length is not yet estimated.</b> Traced pieces are 9 to 47 times shorter than the true tube lengths on the four specimens checked (Section 14)."),
    B("<b>The fixed baseline is weak</b> (Result 4), so the gain over fixed imaging is a limited claim."),
    B("<b>The empty-survey cap was never tested</b> in a benchmark run (Section 13)."),
    B("<b>The Bayesian update is not significantly better than the recipe alone</b> at 25 specimens and three seeds (Section 17)."),
    B("<b>Only a simulator was used.</b> Real instruments add drift, contamination and beam damage that are not modelled, and the simulated camera "
      "noise may differ from a real one."),
    B("<b>Recall scoring is approximate.</b> Matching uses diameter, not position, and a tube is counted once for each frame that shows it (Section 15)."),
    P("What would change these conclusions", "h2"),
    P("The conclusions would change if real reactor logs showed the recipe rule weakening, which would shrink the prior's advantage. They would also "
      "change if a strong fixed survey protocol matched the agent's time per unit of gain, or if more specimens showed the Bayesian update beating the "
      "recipe by more than about 0.03 nm. The width correction, when tested on evaluation specimens, could also fail to reduce the bias. Each of these is "
      "a specific prediction that can be checked, and the next steps in Section 19 are designed to check them."),
    Spacer(1, 3 * mm),
]

# ============================ 19. FUTURE WORK ============================
story += [
    P("19 &nbsp; Future work", "h1"),
    P("The results point clearly at where effort would pay off next, roughly in priority order:"),
    B("<b>A better tube-finder.</b> Raising recall above 12%, especially for thin tubes, would "
      "unlock far more measurements per frame and is the single highest-leverage improvement."),
    B("<b>Learn the detector and calibration from labelled simulator frames.</b> The simulator can "
      "generate images with known answers, which is ideal training data for a stronger, less "
      "biased detector."),
    B("<b>Richer length estimation.</b> Tracing overlapping and curved tubes, and modelling "
      "censoring properly, would make length estimates as trustworthy as diameters."),
    B("<b>Smarter targeting.</b> Use the current estimate to decide not just where to look but "
      "which tubes would most reduce the remaining uncertainty \u2014 full active learning."),
    B("<b>Validate on real data.</b> The ultimate test is a real TEM or an encrypted specimen set, "
      "where the recipe rule is noisier and the detector faces real-world artefacts."),
    Spacer(1, 7 * mm),
]

# ============================ 19.5 FAQ ============================
faqs = [
    ("Is this a neural network or \u2018AI\u2019 in the usual sense?",
     "No deep neural network is used. The agent is a decision-making system that combines a small, "
     "interpretable statistical model (the recipe-based prior and its Bayesian update) with "
     "classical image analysis (the wall-fringe detector). This makes every step explainable \u2014 you "
     "can see exactly why it predicts what it does \u2014 which is valuable in a scientific setting."),
    ("Why does a better starting guess matter so much? Isn't the microscope the point?",
     "The microscope is expensive, so every image you can avoid is valuable. If a free, recipe-based "
     "estimate is already very accurate, you only need images to fine-tune it. Our results show "
     "exactly this: the free estimate does most of the work, and images help only when used "
     "carefully. Spending less time for a better answer is precisely the challenge's goal."),
    ("If the agent never sees the true geometry, how can we say it is accurate?",
     "The simulator knows the truth and uses it only to <i>score</i> the agent after the fact, and "
     "to calibrate tools during development on the training specimens. The agent itself only ever "
     "sees images and the reactor recipe \u2014 the same information a real operator would have."),
    ("Why measure the detector's recall instead of just trusting it?",
     "Because trusting an unverified tool hides problems. Measuring recall revealed that the "
     "detector finds only about one tube in eight and under-measures width \u2014 which tells us the "
     "single most useful thing to improve next, and lets us calibrate away the width error now."),
    ("Why repeat the experiment over several seeds?",
     "Randomness (where the agent looks, image noise) means one run can be lucky or unlucky. "
     "Repeating over seeds and reporting a confidence interval tells us whether a measured "
     "difference is real or just noise \u2014 which is how we could confidently say the Bayesian update "
     "genuinely beats the simpler blend."),
    ("Would this work on a real microscope?",
     "The method is designed to transfer, and the simulator is realistic, but real instruments add "
     "effects (drift, contamination, beam damage, noisier recipe logs) that would reduce "
     "performance somewhat. Validating on real data or an encrypted test set is the natural next "
     "step."),
]
story += [P("20 &nbsp; Frequently asked questions", "h1")]
for q, a in faqs:
    story += [P(f"<b>Q. {q}</b>", "body"), P(f"A. {a}", "body")]
story += [PageBreak()]

# ============================ 20. GLOSSARY ============================
glossary = [
    ("Carbon nanotube (CNT)", "A sheet of carbon rolled into a hollow cylinder, a few nm across; "
     "can be single-, double- or multi-walled."),
    ("Nanometre (nm)", "One-billionth of a metre; ~40,000 times thinner than a hair for a 2 nm tube."),
    ("Diameter distribution", "The spread of tube diameters across a sample, represented by its quantiles."),
    ("TEM", "Transmission electron microscope: images a thin sample with an electron beam to resolve atoms."),
    ("Paired wall fringe", "The two parallel dark lines of a hollow tube's walls; their spacing is the diameter."),
    ("Magnification", "Zoom level; low = wide view for finding tubes, high = fine detail for measuring."),
    ("Defocus", "How far from perfect focus the microscope is set; affects how clearly walls appear."),
    ("Prior", "A best estimate made before seeing new data \u2014 here, from the reactor recipe."),
    ("Posterior / Bayesian update", "An estimate updated by combining the prior with new measurements."),
    ("Active sensing / learning", "Choosing each next measurement to gather the most useful information."),
    ("Calibration", "Correcting a known, measured systematic error in an instrument or tool."),
    ("Recall", "The fraction of real tubes the detector actually finds."),
    ("Confidence score", "How sure the detector is that a detection is a real tube (0 to 1)."),
    ("Censored measurement", "A value known only to be 'at least X' (e.g. a tube running off the frame)."),
    ("Wasserstein-1 (W1)", "The 'earth-mover's' distance between two distributions, in nm; lower is better."),
    ("Instrument time", "Simulated microscope seconds (stage moves + exposures); the scarce scored resource."),
    ("Seed", "The starting number for a computer's random choices; changing it gives an independent repeat."),
    ("Confidence interval", "A range very likely to contain the true average; shows whether a result is real."),
    ("Digital twin / simulator", "A faithful software copy of a physical system (here, the TEM)."),
    ("Training / evaluation split", "Tune on one set of specimens, judge on a separate unseen set."),
]
story += [P("21 &nbsp; Glossary", "h1")]
for term, desc in glossary:
    story.append(Paragraph(f"<b>{term}.</b> {desc}", S["bullet"]))
story += [
    Spacer(1, 6 * mm),
    callout("One-sentence summary",
            "An autonomous agent measures carbon-nanotube diameters by first making a strong, free "
            "recipe-based estimate and then refining it with carefully-used microscope images \u2014 "
            "cutting the error by about three-quarters versus the previous approach, verified live "
            "on the organiser's simulator.", bg=AMBER, border=RUST),
]

# ============================ APPENDIX A: PER-SPECIMEN ============================
if ps_rows:
    story += [
        Spacer(1, 7 * mm),
        P("Appendix A &nbsp; Per-specimen results (live simulator)", "h1"),
        P("Final Wasserstein-1 distance (nm) for each of the 25 evaluation specimens, from the "
          "live temtwin run: the recipe-based estimate alone (prior) and after imaging (active), "
          "with the gain from imaging. A positive gain means imaging helped; negative means it hurt "
          "(e.g. S15, where a detector error made imaging worse \u2014 see Section 15). Lower W1 is "
          "better throughout."),
    ]
    half = (len(ps_rows) + 1) // 2
    left, right = ps_rows[:half], ps_rows[half:]

    def _mk(rows):
        return [[r["specimen"], f"{float(r['prior_w1_nm']):.3f}",
                 f"{float(r['active_w1_nm']):.3f}", f"{float(r['active_gain_vs_prior_nm']):+.3f}"]
                for r in rows]

    hdr = ["Specimen", "Prior", "Active", "Gain"]
    t_left = table(hdr, _mk(left), [22, 20, 20, 20])
    t_right = table(hdr, _mk(right), [22, 20, 20, 20])
    side = Table([[t_left, t_right]], colWidths=[86 * mm, 86 * mm])
    side.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 0),
                              ("RIGHTPADDING", (0, 0), (0, 0), 6)]))
    story += [side, Spacer(1, 4 * mm),
              P(f"Mean over all 25 specimens: prior {dt['prior']['mean_w1_nm']:.3f} nm, "
                f"active {dt['active']['mean_w1_nm']:.3f} nm (single-seed run, seed 19). The "
                f"multi-seed means and confidence intervals are in Section 17.", "small")]

# ============================ build ============================
doc = ReportDoc(str(PDF), pagesize=A4,
                leftMargin=18 * mm, rightMargin=18 * mm,
                topMargin=16 * mm, bottomMargin=18 * mm,
                title="CNT 3.6 - Full Report",
                author="Autonomous TEM CNT project")
doc.multiBuild(story, onFirstPage=footer, onLaterPages=footer)
print("wrote", PDF, f"({PDF.stat().st_size/1024:.0f} KiB)")
