import pandas as pd, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, re
from reportlab.platypus import *
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase.pdfmetrics import stringWidth

NAVY=colors.HexColor('#172235'); INK=colors.HexColor('#202b3b')
CORAL=colors.HexColor('#e96f63'); GOLD=colors.HexColor('#bd8d28')
PALE=colors.HexColor('#f3f5f7'); LINE=colors.HexColor('#d6dde5')
MUTED=colors.HexColor('#586579'); GREEN=colors.HexColor('#e6f2ec')
S=getSampleStyleSheet()
S['BodyText'].fontName='Helvetica'; S['BodyText'].fontSize=9.2; S['BodyText'].leading=12.2; S['BodyText'].textColor=INK; S['BodyText'].spaceAfter=5
S['Title'].fontName='Helvetica-Bold'; S['Title'].fontSize=23; S['Title'].leading=27; S['Title'].textColor=NAVY; S['Title'].spaceAfter=10
S['Heading2'].fontName='Helvetica-Bold'; S['Heading2'].fontSize=13; S['Heading2'].leading=16; S['Heading2'].textColor=NAVY; S['Heading2'].spaceBefore=10; S['Heading2'].spaceAfter=5
S['Code'].fontName='Courier'; S['Code'].fontSize=6.3; S['Code'].leading=8; S['Code'].textColor=INK
P=lambda t,s='BodyText':Paragraph(t,S[s]); H=lambda t:P(t,'Heading2')
B=lambda items:[P(i,'BodyText') for i in ['&bull; '+x for x in items]]
def T(df):
    d=[list(df.columns)]+[[f'{v:,.2f}' if isinstance(v,float) else str(v) for v in r] for r in df.values]
    table=Table(d,repeatRows=1,hAlign='LEFT')
    commands=[('FONTSIZE',(0,0),(-1,-1),7.2),('TEXTCOLOR',(0,0),(-1,-1),INK),('GRID',(0,0),(-1,-1),.35,LINE),('BACKGROUND',(0,0),(-1,0),NAVY),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]
    for i in range(1,len(d)):
        commands.append(('BACKGROUND',(0,i),(-1,i),PALE if i%2 else colors.white))
    table.setStyle(commands)
    return table
R=lambda n:pd.read_csv(f'outputs/{n}.csv')
def fig(name):
    plt.tight_layout(pad=1.2); plt.savefig(f'outputs/{name}.png',dpi=180,bbox_inches='tight',facecolor='#ffffff'); plt.close(); return Image(f'outputs/{name}.png',width=455,height=205)
def plot_theme(ax):
    ax.set_facecolor('#f7f8fa'); ax.grid(axis='y',color='#dfe5ec',linewidth=.8); ax.set_axisbelow(True)
    for side in ('top','right'): ax.spines[side].set_visible(False)
    for side in ('left','bottom'): ax.spines[side].set_color('#cbd4df')
    ax.tick_params(colors='#526074',labelsize=8)
nv=R('novelty'); fig0,ax=plt.subplots(figsize=(8,3.45)); plot_theme(ax); ax.fill_between(range(1,9),nv.lo,nv.hi,color='#e96f63',alpha=.16); ax.errorbar(range(1,9),nv['diff'],yerr=[nv['diff']-nv.lo,nv.hi-nv['diff']],marker='o',markersize=4,capsize=3,color='#e96f63',linewidth=2); ax.axhline(0,c='#526074',lw=.9,ls='--'); ax.set_xlabel('Study week',color='#526074'); ax.set_ylabel('Extra night orders / user',color='#526074'); ax.set_title('Free delivery lift fades across the launch weeks',loc='left',color='#172235',fontsize=11,fontweight='bold'); novelty=fig('novelty')
sc=R('scenarios'); fig0,ax=plt.subplots(figsize=(8,3.45)); plot_theme(ax); ordered=sc.iloc[::-1]; ax.barh(ordered.scenario,ordered.night_cm/1e5,color=['#e96f63' if v<0 else '#64ae88' for v in ordered.night_cm],height=.62); ax.axvline(0,color='#526074',lw=.9); ax.set_xlabel('Contribution (Rs lakh)',color='#526074'); ax.set_title('Eight-week scenarios · after store cost, before refunds',loc='left',color='#172235',fontsize=11,fontweight='bold'); scen=fig('scenarios')

def page_chrome(canvas,doc):
    canvas.saveState(); w,h=A4
    canvas.setFillColor(NAVY); canvas.rect(0,h-9,w,9,stroke=0,fill=1)
    canvas.setFillColor(CORAL); canvas.rect(0,h-9,118,9,stroke=0,fill=1)
    canvas.setStrokeColor(LINE); canvas.setLineWidth(.5); canvas.line(38,27,w-38,27)
    canvas.setFont('Helvetica',7.5); canvas.setFillColor(MUTED)
    canvas.drawString(38,16,'ZIPPTO  /  NIGHT OWL   •   INTERNAL ANALYSIS')
    canvas.drawRightString(w-38,16,str(doc.page))
    canvas.restoreState()
memo=[P('To: CFO &nbsp;&nbsp; Re: Night Owl (00:00-04:00) &nbsp;&nbsp; Data: 28 Sep to 22 Nov 2026'),
 H('Decision'),P('<b>Do not keep Night Owl in its current form.</b> (1) End free night delivery now and charge Rs 25. (2) Close night operations in Hyderabad and Gurugram. (3) Keep Bengaluru and Mumbai for 8 more weeks, with a hard gate: break even <i>after refunds</i> or close.'),
 H('Evidence')]+B([
 '<b>Nights lose money.</b> Rs -21.52 per night order against Rs +97.17 by day; Rs 6.3 lakh lost in 8 weeks. Each order earns Rs 48.71 before store cost, so a store-night needs 47 orders to break even; it gets 33. Rs -34 per order after refunds.',
 '<b>The loss is concentrated.</b> Per night order: Hyderabad Rs -52, Gurugram Rs -51, Mumbai Rs -9, Bengaluru Rs -2. Closing the first two removes about Rs 5.3 lakh of the Rs 6.3 lakh.',
 '<b>Free delivery costs more than it brings.</b> Night orders per user rose 14.9%, but total margin per user fell Rs 7.47 (95% CI Rs -13.77 to -1.16). The weekly order lift fell from 37% in week 1 of launch to zero in week 8.'])+[
 H('What the numbers say after the changes (8 weeks, night contribution)'),
 T(sc[['scenario','night_orders','night_cm']].rename(columns={'night_orders':'night orders','night_cm':'contribution Rs'})),
 P('Bengaluru + Mumbai with a fee is only about Rs +0.6 lakh <b>before</b> refunds, and about Rs -1.7 lakh if refunded GMV is charged in full. The gate therefore matters: test 3 night stores per city instead of 4. After refunds that gives about Rs +0.8 lakh if all demand is retained, and about zero at 90%.'),
 H('Risks')]+B([
 '<b>Growth could be right over a longer horizon.</b> 86% of night customers reorder at night, but 8 weeks cannot measure retention or lifetime value. We see no spill-over into day orders (experiment: +1.0%, CI -0.8% to +2.7%).',
 '<b>The fee scenario is an extrapolation.</b> It assumes everyone behaves like the control group; withdrawing a perk may cost more orders than never offering it.',
 '<b>Service and quality.</b> Night on-time is 80% against a 15-minute promise (day: 67% against 10 minutes), so the two are not comparable. Night refunds are 2.7% of GMV against 1.8%. Fewer stores means longer rides.',
 '<b>Closing a city may hurt brand or day retention</b> in ways this data does not show. Store cost is assumed avoidable on closure.'])
memo_doc=SimpleDocTemplate('outputs/cfo_memo.pdf',pagesize=A4,topMargin=34,bottomMargin=36,leftMargin=42,rightMargin=42,title='CFO memo')
memo_doc.build([P('NIGHT SHIFT  /  DECISION NOTE','Heading2'),P('Zippto Night Owl: are late-night orders making or losing money?','Title')]+memo,onFirstPage=page_chrome,onLaterPages=page_chrome)
story=[P('FIELD NOTE  /  16 WEEKS  /  4 CITIES','Heading2'),P('Zippto Night Owl: are late-night orders making or losing money?','Title'),P('A unit-economics and experiment readout for the midnight-to-4 AM launch.','BodyText')]+memo+[PageBreak(),H('1. Data quality')]
dq=pd.DataFrame([['Duplicate order rows (same order_id and status)','3,702','Kept one; pairs identical after IST conversion. A full-row match finds only 1,133'],
 ['UTC timestamps (legacy_pos, trailing Z)','102,224','Added 5h30m before any night/day or launch filter'],
 ['City spellings (Bombay, BLR, Hyd, case, spaces)','102,359','City taken from the store master by store_id'],
 ['Test orders (is_test, C_TEST_QA, Rs 1)','917 (900 after dedup)','Removed'],
 ['Refunds as negative rows','10,005 (clean)','Joined to the parent order. They are stamped 6h later, so their own time would misclassify night refunds'],
 ['Cancelled orders','8,661 (clean)','Excluded']],columns=['Issue','Rows','Fix'])
story+=[Table([list(dq.columns)]+[[P(str(c)) for c in r] for r in dq.values],colWidths=[170,75,270],style=[('GRID',(0,0),(-1,-1),.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP')]),
 P('Counts: 340,249 raw, 336,547 after dedup, 335,647 after test removal, 316,981 delivered.'),
 H('2. Unit economics'),P('Margin = 22% x (GMV - discount) + delivery fee - rider cost by hour - Rs 7 packaging - night store cost. Store cost is Rs 2,300 x 16 night stores x 56 nights = Rs 20,60,800, spread over each store-night\'s orders (every store-night had orders). Refunds are not in the headline, following the cost sheet definition; cm_after_refunds deducts the full refunded GMV as a conservative case.')]
cols=['orders','gmv','net_revenue','rider_cost','packaging','store_cost','cm','cm_after_refunds']
for n,k in [('econ_band',['hour_band']),('econ_band_city',['hour_band','city'])]: story+=[T(R(n)[k+cols]),Spacer(1,8)]
story+=[H('3. The 12 questions')]
for b in open('outputs/answers.md').read().split('\n## ')[1:]:
    t,res,sql=re.match(r'(.*?)\n```\n(.*?)\n```\n```sql\n(.*?)\n```',b,re.S).groups()
    story+=[P(f'<b>{t}</b>'),Preformatted(res,S['Code']),Preformatted(sql,S['Code'],maxLineLength=95,newLineChars='')]
ex=R('experiment')[['metric','free','control','diff','lo','hi','p']].round(4).astype(str)
story+=[H('4. Experiment readout'),P('21,098 free vs 20,902 control. Sample ratio p=0.34, city mix p=0.49, pre-launch orders p=0.83 and GMV p=0.53. <b>One imbalance:</b> free-group users signed up 3 days later on average (p=0.009). Adjusting for signup date, city and pre-launch orders leaves the order effect at +0.097 (CI 0.067 to 0.127) and total margin at Rs -7.12 (CI -12.29 to -1.95).'),T(ex),
 P('Intervals are 95%, unadjusted for multiple comparisons. Per-order metrics use user-clustered (delta method) errors. AOV, frequency per converter and per-order margin condition on ordering, so read them as descriptive. Conversion did not move; the extra orders came from people ordering more often. Variable margin excludes store cost, which does not change with the arm.'),
 Spacer(1,6),novelty,P('The weekly difference trends down (per-user slope p&lt;0.001). This fits a novelty effect, though 8 weeks cannot rule out other time effects.'),
 H('5. Bonus: do night users order more by day?'),P('No evidence that they do. Night users and others had similar day ordering before and after launch; difference-in-differences is -0.007 orders per week (CI -0.014 to +0.001). This comparison is observational, so the randomised +1.0% (not significant) is the stronger test.'),T(R('did').round(4)),
 H('6. Bonus: 4-week night demand forecast'),P('Day-of-week pattern plus log trend. Holdout error (WAPE) is 7.8% at 14 days and 8.3% at 28 days, about 0.1 to 0.3 points better than a day-of-week average. The model was picked on these holdouts, so treat the error as optimistic. It assumes the current half-free policy and no festivals or New Year effect, which matters for late December.'),
 T(R('forecast_weekly').rename(columns={'Unnamed: 0':'week ahead'}).round(0)),P('Week 1 is the week starting 23 November 2026, directly after the data ends.'),
 H('7. Bonus: break-even scenarios'),scen,T(sc),
 H('8. AI judgment'),P('AI (Claude) wrote the SQL, statistics, charts, dashboard and drafts.'),
 P('<b>Checks:</b> verify.py recomputes Q1, Q3, night margin (Q6), Q8 and the Q12 lift in pandas without the SQL; all match. This is a check of the arithmetic, not of the definitions, and was also written by AI. Duplicate pairs and refund timing were profiled before rules were set.'),
 P('<b>Where it was wrong:</b> the first lift formula divided by the signed control value. With a negative baseline (night margin per order, Rs -8 to Rs -33) that reports a large worsening as a positive "lift" of about +296%. It was fixed to divide by the absolute value. The first SQL also failed to parse (week used as an alias without AS).')]
report_doc=SimpleDocTemplate('outputs/report.pdf',pagesize=A4,topMargin=37,bottomMargin=38,leftMargin=39,rightMargin=39,title='Night Owl report')
report_doc.build(story,onFirstPage=page_chrome,onLaterPages=page_chrome)
