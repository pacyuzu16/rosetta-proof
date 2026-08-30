import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (BaseDocTemplate, Frame, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

INK=colors.HexColor("#1B2430"); MUTED=colors.HexColor("#5C6B7A")
ACCENT=colors.HexColor("#C2410C"); SAYBG=colors.HexColor("#FFF7ED")
SHOWBG=colors.HexColor("#EFF6FF"); WHYBG=colors.HexColor("#F5F5F4")
LINE=colors.HexColor("#D6DCE3")
WPM=140

def S(n,**kw):
    b=dict(fontName="Helvetica",fontSize=10,leading=14,textColor=INK); b.update(kw)
    return ParagraphStyle(n,**b)

H1=S("H1",fontName="Helvetica-Bold",fontSize=26,leading=30)
SUB=S("SUB",fontSize=12,leading=17,textColor=MUTED)
H2=S("H2",fontName="Helvetica-Bold",fontSize=15,leading=19)
LBL=S("LBL",fontName="Helvetica-Bold",fontSize=8.5,leading=11,textColor=ACCENT)
BODY=S("BODY",fontSize=10,leading=14.5)
LINE_S=S("LINE",fontSize=11,leading=17,leftIndent=10,spaceAfter=5)
SMALL=S("SMALL",fontSize=8.5,leading=12,textColor=MUTED)
VAL=S("VAL",fontSize=9.5,leading=13)
KEY=S("KEY",fontName="Helvetica-Bold",fontSize=9.5,textColor=ACCENT)

def words(lines):
    t=" ".join(lines); t=re.sub(r"<[^>]+>"," ",t); t=re.sub(r"&[a-z]+;"," ",t)
    return len(t.split())

def box(label,flow,bg,accent=False):
    inner=[[Paragraph(label,LBL)]]+[[f] for f in flow]
    t=Table(inner,colWidths=[158*mm])
    st=[("BACKGROUND",(0,0),(-1,-1),bg),
        ("LEFTPADDING",(0,0),(-1,-1),9),("RIGHTPADDING",(0,0),(-1,-1),9),
        ("TOPPADDING",(0,0),(0,0),7),("BOTTOMPADDING",(0,0),(0,0),3),
        ("TOPPADDING",(0,1),(-1,-1),1),("BOTTOMPADDING",(0,1),(-1,-1),2),
        ("BOTTOMPADDING",(0,-1),(-1,-1),8),
        ("LINEBEFORE",(0,0),(0,-1),2.2,ACCENT if accent else LINE)]
    t.setStyle(TableStyle(st)); return t

def hdr(c,doc):
    c.saveState(); c.setStrokeColor(LINE); c.setLineWidth(0.6)
    c.line(26*mm,282*mm,184*mm,282*mm)
    c.setFont("Helvetica",7.5); c.setFillColor(MUTED)
    c.drawString(26*mm,285*mm,"ROSETTA PROOF  ·  SOLUTION VIDEO GUIDE")
    c.drawRightString(184*mm,285*mm,"micro1 Frontier Engineering Challenge 2026")
    c.drawCentredString(105*mm,12*mm,str(doc.page)); c.restoreState()

SECTIONS=[
("1. The bug","0:00","Terminal. Run it live:<br/><font face='Courier-Bold'>python3 -m rosetta_proof.cli demo</font><br/>Takes 2 seconds. Leave the output on screen.",
 ["These four JavaScript functions came from Python. A top AI model wrote them. They look correct.",
  "<b>top_n</b> &mdash; the three biggest numbers. Python says 100. JavaScript says 9.",
  "<b>wrap_index</b> &mdash; a ring buffer index. Python says 2. JavaScript says minus 1.",
  "Empty buffer? Python raises an error. JavaScript just returns NaN.",
  "Nothing crashed. No test failed. Every answer is wrong &mdash; and confident.",
  "<b>A reviewer approved this code.</b>"],
 "This is the hook. If you nail one section, nail this one."),

("2. Who has this problem","0:45","README.md, &lsquo;Who has this problem&rsquo;. Or just your face.",
 ["This is a language migration. A Python service moving to Node.",
  "The old code is the spec. &lsquo;Same as before&rsquo; is the whole job.",
  "Writing the code is not the hard part. The model does that in seconds.",
  "<b>Proving it behaves the same is the hard part.</b>",
  "And reading code does not catch negative zero."],
 "15 points ride on a clear user with a real bottleneck."),

("3. The baseline","1:15","<font face='Courier'>results/translations/baseline/slugify.mjs</font>. Scroll the body, then highlight line 1.",
 ["The simple baseline is one prompt: &lsquo;translate this file&rsquo;.",
  "The logic is very good. Correct Unicode handling. It knew every trap I planted.",
  "Then it added this import. That package is not installed.",
  "<b>The file never loads. Zero percent.</b>",
  "This surprised me. The model got the hard part right &mdash; then shipped something that does not run."],
 "Admitting your premise was wrong buys more credibility than any result."),

("4. One real execution","1:50","<font face='Courier'>traces/walkthrough_slugify.md</font>. Show the round table.",
 ["So the agent does not trust the translation. It tests it.",
  "It builds hundreds of inputs where the two languages disagree. Huge numbers. Negative zero. Emoji.",
  "It runs both versions and compares every result.",
  "Sixteen failure types &mdash; because different bugs need different fixes.",
  "Then it shows the repair agent a real failing case.",
  "<b>And it keeps a fix only if the score actually improves.</b> The model does not grade its own work."],
 "30 points ride on purposeful agent design. The last line is the strongest thing here."),

("5. Results","2:35","README.md results table. Point at the rows.",
 ["Twelve tasks. Fifteen hundred test cases. Same model on both sides.",
  "<b>Two of twelve baseline files would not even load. Now zero.</b>",
  "Silent wrong answers &mdash; no crash, just wrong &mdash; dropped from 15 percent to 6.",
  "Equivalence went from 67 to 94 percent.",
  "This second row is the honest one. Some failures come from the language boundary, not the code. Nobody can fix those, so I report them separately."],
 "Lead with the unrunnable count. It sounds like an engineer; a percentage sounds like a benchmark."),

("6. What did not work","3:20","README.md ablation table. Point at &lsquo;Translator context only&rsquo;.",
 ["Now the surprise.",
  "I tested each part by removing it.",
  "Memory: no difference. Adversarial inputs: no difference.",
  "The repair loop &mdash; the heart of this project &mdash; <b>zero point three points</b>.",
  "This row is just the prompt, no repair at all: 94 percent.",
  "<b>The prompt did 27 points. All my machinery did 0.3.</b>",
  "One result was even wrong. The adversary first looked like plus nine. That was a broken file my own tool mis-scored."],
 "Three withdrawn claims and a retracted result. This is why they will trust everything else."),

("7. Hot take","4:05","Your face, or the README hot take. Slow down.",
 ["So was the loop useless? No.",
  "Without it I would have said: &lsquo;my pipeline improved translation by 27 points&rsquo;. True on average. Wrong in every detail.",
  "It also caught four bugs in my own measurement.",
  "<b>A verification loop is worth it for what it tells you, before what it fixes.</b>",
  "It shows you which of your ideas are real. Most of mine were not."],
 "End on &lsquo;were not&rsquo; and stop. No summary, no thank-you."),
]

story=[Spacer(1,28*mm),Paragraph("Solution Video Guide",H1),
       Paragraph("Rosetta Proof &mdash; short lines, easy to read aloud",SUB),Spacer(1,9*mm)]
tot=sum(words(s[4]) for s in SECTIONS)
cover=Table([[Paragraph(k,KEY),Paragraph(v,VAL)] for k,v in [
 ("Narration",f"{tot} words &mdash; about {tot/WPM*60/60:.1f} minutes of talking"),
 ("Plus","~10s for the live demo, plus pauses between sections"),
 ("Total","about 4 minutes 30 &mdash; comfortably inside the 5:00 limit"),
 ("Tool","Cmd+Shift+5 on macOS. Nothing to install."),
 ("Method","Record each section separately. Redo only what you fumble."),
]],colWidths=[26*mm,132*mm])
cover.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),
 ("BOTTOMPADDING",(0,0),(-1,-1),7),("LINEBELOW",(0,0),(-1,-2),0.4,LINE)]))
story+=[cover,Spacer(1,10*mm),
        box("HOW TO USE THIS",[Paragraph("Each bullet is one spoken sentence. Say it, pause, "
            "say the next. Do not read it as a paragraph &mdash; short lines land better and "
            "are far easier to deliver without stumbling.",BODY)],SAYBG,accent=True)]

for title,start,show,say,why in SECTIONS:
    story.append(PageBreak())
    w=words(say); secs=w/WPM*60
    head=Table([[Paragraph(title,H2),
                 Paragraph(f"{start} &nbsp;·&nbsp; {w} words &nbsp;·&nbsp; ~{secs:.0f}s",
                 S("T",fontName="Courier-Bold",fontSize=9,textColor=ACCENT,alignment=2))]],
               colWidths=[100*mm,58*mm])
    head.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LEFTPADDING",(0,0),(-1,-1),0)]))
    story+=[head,Spacer(1,2*mm),
            box("SHOW",[Paragraph(show,BODY)],SHOWBG),Spacer(1,3*mm),
            box("SAY",[Paragraph("&bull;&nbsp; "+l,LINE_S) for l in say],SAYBG,accent=True),
            Spacer(1,3*mm),
            box("WHY IT MATTERS",[Paragraph(why,SMALL)],WHYBG)]

story.append(PageBreak())
story+=[Paragraph("Before you upload",H2),Spacer(1,3*mm)]
chk=[["","Under 5:00"],["","The demo ran live on camera, not a screenshot"],
     ["","Terminal text readable at half size"],["","Clear audio, notifications off"],
     ["","You said &lsquo;two of twelve would not even load&rsquo;"],
     ["","You said at least one thing that did not work"],
     ["","Uploaded, and the link opens in a private window"]]
t=Table([[a,Paragraph(b,VAL)] for a,b in chk],colWidths=[8*mm,150*mm])
t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),
 ("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7),
 ("LINEBELOW",(0,0),(-1,-2),0.4,LINE),("GRID",(0,0),(0,-1),0.9,MUTED)]))
story+=[t,Spacer(1,8*mm),
        box("IF YOU ONLY HAVE ONE HOUR",[Paragraph("Record sections 1, 5 and 7 only &mdash; "
            "the bug, the results, the hot take. That is a complete, honest two-minute video "
            "covering Problem, Measured Improvement and Insight. A short strong video beats a "
            "long unfinished one. A missing video makes the submission incomplete.",BODY)],
            SAYBG,accent=True)]

doc=BaseDocTemplate("Rosetta_Proof_Video_Guide.pdf",pagesize=A4,
    leftMargin=26*mm,rightMargin=26*mm,topMargin=24*mm,bottomMargin=20*mm,
    title="Rosetta Proof - Solution Video Guide",author="pacyuzu")
doc.addPageTemplates([PageTemplate(id="p",
    frames=[Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id="f")],onPage=hdr)])
doc.build(story)
print(f"built. narration {tot} words = {tot/WPM*60:.0f}s ({tot/WPM:.1f} min) of talking")
for title,start,show,say,why in SECTIONS:
    print(f"  {title:<26}{words(say):>4}w {words(say)/WPM*60:>5.0f}s")
