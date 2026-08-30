from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle, KeepTogether)

INK   = colors.HexColor("#1B2430")
MUTED = colors.HexColor("#5C6B7A")
ACCENT= colors.HexColor("#C2410C")
SAY   = colors.HexColor("#FFF7ED")
SHOW  = colors.HexColor("#EFF6FF")
WHY   = colors.HexColor("#F5F5F4")
LINE  = colors.HexColor("#D6DCE3")

ss = getSampleStyleSheet()
def S(name, **kw):
    base = dict(fontName="Helvetica", fontSize=10, leading=14, textColor=INK)
    base.update(kw); return ParagraphStyle(name, **base)

H1    = S("H1", fontName="Helvetica-Bold", fontSize=26, leading=30, spaceAfter=4)
SUB   = S("SUB", fontSize=12, leading=17, textColor=MUTED)
H2    = S("H2", fontName="Helvetica-Bold", fontSize=15, leading=19,
          textColor=INK, spaceBefore=14, spaceAfter=6)
LBL   = S("LBL", fontName="Helvetica-Bold", fontSize=8.5, leading=11,
          textColor=ACCENT)
BODY  = S("BODY", fontSize=10, leading=14.5)
QUOTE = S("QUOTE", fontSize=10.5, leading=16, textColor=INK)
SMALL = S("SMALL", fontSize=8.5, leading=12, textColor=MUTED)
MONO  = S("MONO", fontName="Courier-Bold", fontSize=9.5, leading=13, textColor=INK)

def box(label, content, bg, style=BODY):
    inner = [[Paragraph(label, LBL)], [Paragraph(content, style)]]
    t = Table(inner, colWidths=[158*mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("LEFTPADDING", (0,0), (-1,-1), 9), ("RIGHTPADDING", (0,0), (-1,-1), 9),
        ("TOPPADDING", (0,0), (0,0), 7),   ("BOTTOMPADDING", (0,0), (0,0), 1),
        ("TOPPADDING", (0,1), (0,1), 1),   ("BOTTOMPADDING", (0,1), (-1,-1), 8),
        ("LINEBEFORE", (0,0), (0,-1), 2.2, ACCENT if bg is SAY else LINE),
    ]))
    return t

def header(fn, doc):
    fn.saveState()
    fn.setStrokeColor(LINE); fn.setLineWidth(0.6)
    fn.line(26*mm, 282*mm, 184*mm, 282*mm)
    fn.setFont("Helvetica", 7.5); fn.setFillColor(MUTED)
    fn.drawString(26*mm, 285*mm, "ROSETTA PROOF  ·  SOLUTION VIDEO GUIDE")
    fn.drawRightString(184*mm, 285*mm, "micro1 Frontier Engineering Challenge 2026")
    fn.drawCentredString(105*mm, 12*mm, str(doc.page))
    fn.restoreState()

story = []

# ---------- cover ----------
story += [Spacer(1, 30*mm),
          Paragraph("Solution Video Guide", H1),
          Paragraph("Rosetta Proof &mdash; what to say, what to show, and when", SUB),
          Spacer(1, 10*mm)]
KEY = S("KEY", fontName="Helvetica-Bold", fontSize=9.5, textColor=ACCENT)
VAL = S("VAL", fontSize=9.5, leading=13)
cover = Table([
    [Paragraph("Runtime", KEY),  Paragraph("5:00 maximum &mdash; aim for 4:40", VAL)],
    [Paragraph("Format", KEY),   Paragraph("Screen recording with voice-over", VAL)],
    [Paragraph("Tool", KEY),     Paragraph("Cmd+Shift+5 (built into macOS &mdash; nothing to install)", VAL)],
    [Paragraph("Sections", KEY), Paragraph("7, recorded separately and stitched", VAL)],
    [Paragraph("Worth", KEY),    Paragraph("20 of 100 points (End-to-End Quality), plus it "
                                           "carries every other criterion", VAL)],
], colWidths=[30*mm, 128*mm])
cover.setStyle(TableStyle([
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ("LINEBELOW", (0,0), (-1,-2), 0.4, LINE),
]))
story += [cover, Spacer(1, 12*mm),
          box("THE ONE RULE",
              "Lead with the bug, not the architecture. A judge who sees Python return "
              "<b>100</b> and JavaScript return <b>9</b> in the first twenty seconds will "
              "watch the rest. A judge who sees an architecture diagram first will not.",
              SAY, QUOTE)]

# ---------- setup ----------
story += [PageBreak(), Paragraph("Before you press record", H2),
          Paragraph("Open these in advance and size the terminal font so text is readable "
                    "when the video is scaled down. Judges may watch this in a small window.", BODY),
          Spacer(1, 4*mm)]
NUM = S("NUM", fontName="Helvetica-Bold", fontSize=9.5, textColor=ACCENT)
WHAT = S("WHAT", fontName="Helvetica-Bold", fontSize=9.5)
setup = Table([
    [Paragraph("1", NUM), Paragraph("Terminal", WHAT),
     Paragraph("in the <font face='Courier-Bold'>rosetta-proof</font> directory, "
               "font at 16pt or larger", VAL)],
    [Paragraph("2", NUM), Paragraph("Editor", WHAT),
     Paragraph("<font face='Courier'>results/translations/baseline/slugify.mjs</font>", VAL)],
    [Paragraph("3", NUM), Paragraph("Editor", WHAT),
     Paragraph("<font face='Courier'>README.md</font>, scrolled to the results table", VAL)],
    [Paragraph("4", NUM), Paragraph("Editor", WHAT),
     Paragraph("<font face='Courier'>traces/walkthrough_diff_lists.md</font>", VAL)],
    [Paragraph("5", NUM), Paragraph("Quiet room", WHAT),
     Paragraph("phone silenced, notifications off (Do Not Disturb)", VAL)],
], colWidths=[8*mm, 26*mm, 124*mm])
setup.setStyle(TableStyle([
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("BOTTOMPADDING", (0,0), (-1,-1), 6), ("TOPPADDING", (0,0), (-1,-1), 6),
    ("LINEBELOW", (0,0), (-1,-2), 0.4, LINE),
]))
story += [setup, Spacer(1, 6*mm),
          box("RECORDING TIP",
              "Record each of the seven sections as its own take. If you fumble a line, "
              "redo only that section. Trying to nail five minutes in one pass wastes an hour "
              "and the result sounds tense.", WHY, BODY)]

# ---------- running order ----------
story += [Spacer(1, 6*mm), Paragraph("Running order", H2)]
order = Table([
    ["TIME", "SECTION", "THE POINT"],
    ["0:00", "The bug", "Four wrong answers, delivered confidently"],
    ["0:45", "Who has this problem", "Language migration; 'same as before' is the spec"],
    ["1:15", "The baseline", "Great logic, unrunnable file"],
    ["2:15", "One real execution", "Translate, probe, repair, verify"],
    ["3:15", "Results", "2/12 would not run, now 0/12"],
    ["4:00", "What did not work", "Three components ablated to zero; a retracted result"],
    ["4:40", "Hot take", "What the loop was actually worth"],
], colWidths=[16*mm, 52*mm, 90*mm])
order.setStyle(TableStyle([
    ("FONT", (0,0), (-1,0), "Helvetica-Bold", 8),
    ("TEXTCOLOR", (0,0), (-1,0), colors.white),
    ("BACKGROUND", (0,0), (-1,0), INK),
    ("FONT", (0,1), (0,-1), "Courier-Bold", 9),
    ("FONT", (1,1), (1,-1), "Helvetica-Bold", 9.5),
    ("FONT", (2,1), (2,-1), "Helvetica", 9.5),
    ("TEXTCOLOR", (0,1), (0,-1), ACCENT),
    ("TEXTCOLOR", (2,1), (2,-1), MUTED),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("BOTTOMPADDING", (0,0), (-1,-1), 6), ("TOPPADDING", (0,0), (-1,-1), 6),
    ("LINEBELOW", (0,1), (-1,-2), 0.4, LINE),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#FAFAFA")]),
]))
story += [order]

SECTIONS = [
    ("0:00 &ndash; 0:45", "1. The bug",
     "Terminal, full screen. Run it live &mdash; do not use a screenshot:<br/>"
     "<font face='Courier-Bold'>python3 -m rosetta_proof.cli demo</font><br/>"
     "It finishes in about two seconds. Let the output sit on screen while you talk.",
     "These four JavaScript functions were translated from Python by a frontier model. "
     "They look right. They pass review. Watch what they actually do.<br/><br/>"
     "<b>top_n</b> &mdash; the three largest numbers. Python says one hundred. "
     "JavaScript says nine.<br/><br/>"
     "<b>wrap_index</b> &mdash; an index into a ring buffer. Python says two. JavaScript "
     "says minus one. And when the buffer is empty, Python raises an error while JavaScript "
     "quietly returns NaN &mdash; which flows downstream as if it were a number.<br/><br/>"
     "None of these crash. None fail a happy-path test. Every one is a wrong answer delivered "
     "with total confidence. A reviewer approved this code.",
     "This is the whole pitch. If you only nail one section, nail this one."),

    ("0:45 &ndash; 1:15", "2. Who has this problem",
     "README.md, the section headed &lsquo;Who has this problem&rsquo;. Scroll slowly, or "
     "just show your face &mdash; this part is narration, not demo.",
     "This is the engineer running a language migration. A Python service moving to Node. "
     "The old system <i>is</i> the specification, and &lsquo;behaves the same as before&rsquo; "
     "is the entire requirement.<br/><br/>"
     "Writing the code is not their bottleneck &mdash; a model does that in seconds. Their "
     "bottleneck is proving the new code means the same thing as the old code. And their only "
     "tools are reading it carefully, and hoping the tests were good.<br/><br/>"
     "Reading does not catch negative zero.",
     "Fifteen points ride on a clearly defined user with a real bottleneck. Name the person, "
     "not the technology."),

    ("1:15 &ndash; 2:15", "3. The baseline, and how it really fails",
     "Open <font face='Courier-Bold'>results/translations/baseline/slugify.mjs</font>. "
     "Scroll through the body first, then scroll back to line 1 and highlight the import.",
     "Here is the simple baseline: one direct prompt, &lsquo;translate this file&rsquo;. And "
     "honestly? The logic is excellent. It uses a Unicode property escape for combining marks. "
     "It iterates by code point so astral characters do not split. It knew every trap I "
     "planted.<br/><br/>"
     "Then it added this import. For a package that is not installed. The module does not load "
     "at all. Zero percent.<br/><br/>"
     "That is the thing I got wrong going in. I assumed a frontier model would write subtly "
     "buggy logic. It does not. It gets the hard part right &mdash; and then ships something "
     "that will not run.",
     "Admitting your premise was wrong builds more credibility than any result. Say it plainly."),

    ("2:15 &ndash; 3:15", "4. One real execution",
     "Open <font face='Courier-Bold'>traces/walkthrough_slugify.md</font>. Show the "
     "round-by-round table near the top, then scroll through one repair step.",
     "So the agent does not treat a translation as a deliverable. It treats it as a claim to "
     "be tested.<br/><br/>"
     "It translates. Then a generator builds hundreds of inputs aimed at the places the two "
     "languages disagree &mdash; the two-to-the-fifty-three boundary, negative zero, combining "
     "marks, astral characters. Then an adversary agent proposes more, specific to this "
     "function.<br/><br/>"
     "Both implementations execute. Every difference is classified &mdash; sixteen classes, "
     "because &lsquo;use BigInt&rsquo; and &lsquo;reorder your arithmetic&rsquo; are different "
     "repairs.<br/><br/>"
     "Then the repairer sees the real failing case: this input, Python returned this, your "
     "JavaScript returned that. And critically &mdash; a repair is kept only if measured "
     "equivalence actually improves. The model does not get a vote on its own work. Confident "
     "rewrites that make things worse get rolled back.",
     "Thirty points ride on purposeful agent design. The rollback rule is the single most "
     "impressive sentence here &mdash; do not rush it."),

    ("3:15 &ndash; 4:00", "5. Results",
     "README.md results table, full width. Point at the rows as you say the numbers.",
     "Twelve tasks, fifteen hundred and sixty generated cases per arm, same model and same "
     "evaluation suite for both.<br/><br/>"
     "<b>Two of twelve baseline translations would not even load. Now none of them.</b><br/><br/>"
     "Silent divergences &mdash; wrong answers returned confidently, no crash &mdash; dropped "
     "from fourteen point seven percent to five point six.<br/><br/>"
     "Equivalence went from sixty-seven to ninety-four percent. And the second row is the "
     "honest one: about a hundred failures are precision destroyed at the language boundary "
     "before the function even runs. No translation can fix that. Both arms suffer it equally, "
     "so I report it separately instead of folding it into either score.",
     "Lead with the unrunnable count, not the percentage. &lsquo;Two would not load, now "
     "none&rsquo; sounds like an engineer. &lsquo;94.4 percent&rsquo; sounds like a benchmark."),

    ("4:00 &ndash; 4:40", "6. What did not work",
     "README.md, the ablation table. Point at the second row &mdash; "
     "&lsquo;Translator context only&rsquo;.",
     "Now the part I did not expect.<br/><br/>"
     "I ablated every component. The learned memory: no measurable difference, "
     "identical on all twelve tasks. The adversarial input generator: no measurable "
     "difference. And the repair loop &mdash; the thing this whole project is about "
     "&mdash; contributed <b>three tenths of a percentage point</b>.<br/><br/>"
     "Look at this row. Just the translator prompt, no repair at all, gets ninety-four "
     "point one percent. Telling the model &lsquo;your output will be executed and every "
     "behavioural difference is a failure&rsquo; did twenty-six point eight points. My "
     "entire verification apparatus did nought point three.<br/><br/>"
     "I also had a result that was wrong. The adversary first measured plus nine points. "
     "That turned out to be a truncated file my harness had scored as a failed "
     "translation. The component I was proudest of, winning because of a bug in my own "
     "code.",
     "This section is why judges will trust everything else you said. Three withdrawn "
     "claims and a retracted result is rarer than any win. Do not rush it and do not "
     "apologise for it &mdash; deliver it flatly, as findings."),

    ("4:40 &ndash; 5:00", "7. Hot take",
     "Your face, or the README hot take. Slow down. This is the last thing they hear.",
     "So was the verification loop a waste? No &mdash; and this is the thing I would take "
     "into the next agent I build.<br/><br/>"
     "Without it I would have shipped &lsquo;my multi-agent pipeline improved translation "
     "by twenty-seven points&rsquo;. True in aggregate. False in every detail that "
     "matters. The loop is also what caught four bugs in my own measurement &mdash; each "
     "of which would have become a confident claim in my README.<br/><br/>"
     "<b>A verification loop&rsquo;s value is epistemic before it is corrective.</b> It "
     "earns its cost by telling you which of your ideas are real. Most of mine were "
     "not.<br/><br/>"
     "And that only works if the loop can say <i>why</i>, not just <i>whether</i>. "
     "Instrument attribution, not detection &mdash; then publish what it tells you, "
     "including that your favourite component did nothing.",
     "End on &lsquo;did nothing&rsquo; and stop. No summary, no thank-you &mdash; it "
     "dilutes the line."),
]

for time_s, title, show, say, why in SECTIONS:
    story.append(PageBreak())
    head = Table([[Paragraph(title, H2), Paragraph(time_s, S("T", fontName="Courier-Bold",
                  fontSize=11, textColor=ACCENT, alignment=2))]], colWidths=[118*mm, 40*mm])
    head.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),
                              ("BOTTOMPADDING",(0,0),(-1,-1),2),
                              ("LEFTPADDING",(0,0),(-1,-1),0)]))
    story += [head, Spacer(1, 2*mm),
              box("SHOW", show, SHOW), Spacer(1, 3.5*mm),
              box("SAY", say, SAY, QUOTE), Spacer(1, 3.5*mm),
              box("WHY IT MATTERS", why, WHY, SMALL)]

# ---------- checklist ----------
story.append(PageBreak())
story += [Paragraph("Before you upload", H2)]
chk = [["", "Under 5:00 &mdash; trim section 4 first if you run long"],
       ["", "The <b>demo</b> command runs live on camera, not as a screenshot"],
       ["", "Terminal text readable when the video is scaled to half size"],
       ["", "Audio clear; no background noise or notification sounds"],
       ["", "You said at least one thing that did not work"],
       ["", "You said the words &lsquo;two of twelve would not even load&rsquo;"],
       ["", "Filename is sensible, e.g. rosetta-proof-solution.mp4"],
       ["", "Uploaded and the link opens in a private browser window"]]
chk = [[a, Paragraph(b, VAL)] for a, b in chk]
t = Table(chk, colWidths=[8*mm, 150*mm])
t.setStyle(TableStyle([
    ("FONT", (1,0), (1,-1), "Helvetica", 10),
    ("BOX", (0,0), (0,-1), 0, colors.white),
    ("VALIGN", (0,0), (-1,-1), "TOP"),
    ("TOPPADDING", (0,0), (-1,-1), 7), ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ("LINEBELOW", (0,0), (-1,-2), 0.4, LINE),
    ("GRID", (0,0), (0,-1), 0.9, MUTED),
]))
story += [t, Spacer(1, 8*mm),
          box("IF YOU ONLY HAVE ONE HOUR",
              "Record sections 1, 5 and 7 &mdash; the bug, the results, the hot take. That is "
              "a complete, honest, two-minute video that hits Problem, Measured Improvement and "
              "Insight. A short strong video beats a long unfinished one, and a missing video "
              "makes the submission incomplete.", SAY, BODY)]

doc = BaseDocTemplate("Rosetta_Proof_Video_Guide.pdf", pagesize=A4,
                      leftMargin=26*mm, rightMargin=26*mm,
                      topMargin=24*mm, bottomMargin=20*mm,
                      title="Rosetta Proof - Solution Video Guide",
                      author="pacyuzu")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=header)])
doc.build(story)
print("built Rosetta_Proof_Video_Guide.pdf")
