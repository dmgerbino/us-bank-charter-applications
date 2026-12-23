"""Builds the home page (index.html) and the charter guide (charter-types/index.html).

Applicant reports are their own hand-written pages under <year>/<slug>/index.html and are
not touched by this script. Run: python3 scripts/build_site.py
"""
import os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE='https://dmgerbino.github.io/us-bank-charter-applications/'
CARD_VERSION='2'  # keep in step with CARD_VERSION in scripts/og.py
import json,datetime
_upd=json.load(open(S+'/data/applications.json'))['updated']
UPDATED=datetime.date.fromisoformat(_upd).strftime('%B %-d, %Y')
SITE='U.S. Bank Charter Applications'
def head(title,desc,root,search,path=''):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>(function(){{var t=null;try{{t=localStorage.getItem("usca-theme")}}catch(e){{}}document.documentElement.setAttribute("data-theme",t==="light"?"light":"dark")}})()</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{search}">
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE}{path}og.png?v={CARD_VERSION}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<link rel="canonical" href="{BASE}{path}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:creator" content="@dmgerbino">
<meta name="twitter:image" content="{BASE}{path}og.png?v={CARD_VERSION}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Serif:wght@500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/site.css">
<script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}}}).observe(document,{{childList:true,subtree:true}})</script>
</head>
<body>
'''
THEME_TOGGLE='''<div class="theme"><span id="theme-label" aria-live="polite">Dark mode</span><label class="toggle" for="theme-toggle"><input type="checkbox" id="theme-toggle" role="switch" aria-label="Dark mode" aria-checked="true" checked><span class="toggle-track"></span></label></div>'''
THEME_SCRIPT='''<script>(function(){var r=document.documentElement,t=document.getElementById("theme-toggle"),l=document.getElementById("theme-label");
function a(d){r.setAttribute("data-theme",d?"dark":"light");t.checked=d;t.setAttribute("aria-checked",String(d));l.textContent=d?"Dark mode":"Light mode"}
a(r.getAttribute("data-theme")!=="light");
t.addEventListener("change",function(){a(t.checked);try{localStorage.setItem("usca-theme",t.checked?"dark":"light")}catch(e){}})})()</script>
'''
def bar(root,cur):
    """Same top as David's other report sites: a back link on inner pages, then the byline and the dark-mode switch."""
    back=f'<nav class="pub-nav"><a href="{root}index.html">← All charter applications</a></nav>\n' if root else ''
    return back+f'''<header class="top wrap"><span class="byline">U.S. bank charter tracker by <a href="https://dmgerbino.com">David Gerbino</a></span>{THEME_TOGGLE}</header>
'''
def foot(root):
    return f'''<footer><div class="wrap"><p>By <a href="https://dmgerbino.com">dmgerbino.com</a>. Data from the OCC, FDIC, NCUA, state banking regulators and company filings, as of {UPDATED}. Not investment advice.</p>
<p class="pub-chg"><a href="{root}changes/">Change log</a>: every change to this site, by date.</p></div></footer>
'''+THEME_SCRIPT
# ---------------- latest reports (home page) ----------------
# Built from reports.json, newest first by the day each report was added, so a new report
# shows near the top of the home page as soon as it goes live. The headline comes from the
# report's own <h1>.
import html as _h, re as _re
def _latest_reports(n=3):
    rows={a['id']:a for a in json.load(open(S+'/data/applications.json'))['applications']}
    reps=sorted(json.load(open(S+'/reports.json')),key=lambda r:(r['added'],r.get('updated',''),r['filed']),reverse=True)[:n]
    out=[]
    for r in reps:
        rel=f"{r['year']}/{r['slug']}/"
        page=open(S+'/'+rel+'index.html').read()
        m=_re.search(r'<h1>(.*?)</h1>',page,_re.S)
        hl=_re.sub(r'<[^>]+>','',m.group(1)).strip() if m else ''
        a=rows.get(r['id'],{})
        st=a.get('status','')
        bits=[a.get('charter_type',''),(a.get('city','')+', ' if a.get('city') else '')+a.get('state',''),st]
        added=datetime.date.fromisoformat(r['added']).strftime('%b %-d, %Y')
        meta=' · '.join(_h.escape(b) for b in bits if b)+' · report added '+added
        out.append(f'<a class="card" href="{rel}"><b>{_h.escape(r["institution"])}</b>'
                   +(f'<div class="hl">{_h.escape(hl)}</div>' if hl else '')
                   +f'<div class="m">{meta}</div><div class="go">Read the report</div></a>')
    return ''.join(out)
LATEST_REPORTS=_latest_reports()
# ---------------- index ----------------
idx=head(SITE,'Every new U.S. bank, trust bank, industrial bank and credit union charter application filed in 2025 and 2026, with status, regulator and a report on each applicant.','',
 'A tracker of new U.S. bank and credit union charter applications for 2025 and 2026. Visitors see headline counts, the latest applicant reports, a quarterly bar chart of OCC filings, the latest filings, and a filterable list by charter type, status and year. It is a dark blue and white data page, like a newspaper tracker of bank births.')+bar('','Applications')+'''<main>
<div class="hero"><div class="wrap">
<p class="eyebrow">Bank births · updated '''+UPDATED+'''</p>
<h1>Fintech and crypto firms are lining up to become banks</h1>
<p class="lede">The OCC received 58 new national charter filings from January 2025 to mid-December 2026, twice as many in 2026 as in 2025. Most are trust banks for crypto and payments companies.</p>
<div class="kpis" id="tk"></div>
</div></div>
<section class="alt"><div class="wrap">
<h2>Latest reports</h2>
<p class="note">The newest reports on companies applying to become banks, most recent first.</p>
<div class="latest" id="reports">'''+LATEST_REPORTS+'''</div>
</div></section>
<section><div class="wrap">
<h2>OCC filings doubled in 2026</h2>
<p class="note">New charter filings received by the OCC each quarter.</p>
<div class="key"><span><i style="background:var(--ac)"></i>Full-service national bank</span><span><i style="background:var(--ac2)"></i>National trust bank</span></div>
<div class="cols" id="cols" role="img" aria-label="OCC new charter filings by quarter, 2025 and 2026"></div>
<div class="xl" id="xl"></div><div class="yr"><span>2025</span><span>2026</span></div>
<p class="note">The fourth quarter of 2026 runs through December 17.</p>
</div></section>
<section class="alt"><div class="wrap">
<h2>Latest filings</h2>
<div class="latest" id="latest"></div>
</div></section>
<section><div class="wrap">
<h2>Every filing in 2025 and 2026</h2>
<p class="note">Not sure what a trust bank or an ILC is? The <a href="charter-types/">charter guide</a> explains each type.</p>
<div class="filters">
<label for="ft">Charter type<select id="ft"></select></label>
<label for="fs">Status<select id="fs"></select></label>
<label for="fy">Year filed<select id="fy"><option value="">Any year</option><option>2026</option><option>2025</option><option value="older">Before 2025</option></select></label>
</div>
<p class="note" id="cnt" aria-live="polite"></p>
<table class="stack" id="list"><thead><tr><th>Institution</th><th>Charter</th><th>State</th><th>Filed</th><th>Status</th></tr></thead><tbody></tbody></table>
</div></section>
<section id="method" class="alt"><div class="wrap">
<h2>Method and sources</h2>
<ul class="tight">
<li><b>OCC:</b> the Corporate Applications Search, new charter filings at headquarters from January 1, 2025, read December 18, 2026, plus the OCC's page of pending digital-asset applications. Full-service or trust is read from the OCC's filing code.</li>
<li><b>States:</b> Utah DFI application status (December 7, 2026) and California DFPI's pending applications summary (July 2026). Nevada publishes no list, so Nevada rows come from press reports and are marked.</li>
<li><b>FDIC:</b> the summary of new deposit insurance applications. Rows from it show status as of August 5, 2025.</li>
<li><b>NCUA:</b> press releases on new federal credit union charters. The NCUA publishes no pending list.</li>
<li><b>Wyoming:</b> the Division of Banking says it has approved four SPDI charters and names no pending applicants.</li>
</ul>
<p class="note">Sources: <a href="https://apps.occ.gov/CAS/">OCC Corporate Applications Search</a> · <a href="https://dfi.utah.gov/?p=15">Utah DFI</a> · <a href="https://www.fdic.gov/bank-examinations/summary-new-deposit-insurance-application-activities">FDIC</a></p>
</div></section>
</main>
'''+foot('')+'''<script>
fetch('data/applications.json').then(r=>r.json()).then(J=>{
const D=J.applications||[];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const $=i=>document.getElementById(i);
const fmt=d=>{if(!d)return '';const [y,m,dd]=d.split('-').map(Number);return new Date(y,m-1,dd).toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})};
const n=f=>D.filter(f).length;
const K=[["Filings tracked",D.length,"banks, trusts, ILCs, credit unions"],["Pending",n(r=>r.status==='Pending'),"awaiting a decision"],["Approved or opened",n(r=>r.status==='Approved'||r.status==='Opened'),"includes conditional approvals"],["Denied or withdrawn",n(r=>['Denied','Withdrawn','Deleted'].includes(r.status)),"OCC and Utah"]];
$('tk').innerHTML=K.map(([l,v,c])=>`<div class="kpi"><div class="l">${l}</div><div class="v">${v}</div><div class="c">${c}</div></div>`).join('');
const occ=D.filter(r=>r.source==='OCC Corporate Applications Search');
const qs=[];for(const y of [2025,2026])for(let i=1;i<=4;i++)qs.push([y,i]);
const cnt=qs.map(([y,i])=>{const rs=occ.filter(r=>{const [Y,M]=r.date_filed.split('-').map(Number);return Y===y&&Math.ceil(M/3)===i});return{b:rs.filter(r=>r.charter_type==='National bank').length,t:rs.filter(r=>r.charter_type==='National trust bank').length}});
const mx=Math.max(...cnt.map(c=>c.b+c.t));
$('cols').innerHTML=cnt.map(c=>`<div class="col"><div class="s b" style="height:${c.b/mx*82}%"></div><div class="s t" style="height:${c.t/mx*82}%"></div><em style="bottom:${(c.b+c.t)/mx*82+2}%">${c.b+c.t}</em></div>`).join('');
$('xl').innerHTML=qs.map(([y,i])=>`<span>Q${i}</span>`).join('');
const sorted=[...D].sort((a,b)=>(b.date_filed||b.status_date).localeCompare(a.date_filed||a.status_date));
$('latest').innerHTML=sorted.slice(0,5).map(r=>{const inner=`<b>${esc(r.institution)}</b><div class="m">${esc(r.charter_type)}${r.existing_charter?' (existing bank)':''} · ${esc(r.city?r.city+', ':'')}${esc(r.state)} · filed ${esc(fmt(r.date_filed))}</div>${r.report?'<div class="go">Read the report</div>':''}`;return r.report?`<a class="card" href="${esc(r.report)}">${inner}</a>`:`<div class="card">${inner}</div>`}).join('');
const types=[...new Set(D.map(r=>r.charter_type))],stats=[...new Set(D.map(r=>r.status))];
$('ft').innerHTML='<option value="">All types</option>'+types.map(t=>`<option>${esc(t)}</option>`).join('');
$('fs').innerHTML='<option value="">Any status</option>'+stats.map(t=>`<option>${esc(t)}</option>`).join('');
const row=r=>`<tr><td>${r.report?`<a href="${esc(r.report)}"><b>${esc(r.institution)}</b></a>`:`<b>${esc(r.institution)}</b>`}${r.parent?`<br><span class="note">${esc(r.parent)}</span>`:''}</td><td>${esc(r.charter_type)}<br><span class="note">${esc(r.regulators)}${r.source_type==='press'?' · press report':''}${r.existing_charter?' · existing bank, not a new charter':''}</span></td><td>${esc(r.state)}</td><td class="n">${r.date_filed?esc(fmt(r.date_filed)):'Not published'}</td><td><span class="pill ${esc(r.status)}">${esc(r.status)}</span>${r.status_date?`<br><span class="note">${esc(fmt(r.status_date))}</span>`:''}</td></tr>`;
const draw=()=>{const t=$('ft').value,s=$('fs').value,y=$('fy').value;const rs=sorted.filter(r=>(!t||r.charter_type===t)&&(!s||r.status===s)&&(!y||(y==='older'?r.date_filed&&r.date_filed<'2025':r.date_filed.startsWith(y))));$('list').tBodies[0].innerHTML=rs.map(row).join('');$('cnt').textContent='Showing '+rs.length+' of '+D.length};
['ft','fs','fy'].forEach(i=>$(i).addEventListener('change',draw));draw();
}).catch(()=>{document.getElementById('cnt').textContent='The list did not load. Download it as data/applications.json.'});
</script>
</body>
</html>
'''
open(S+'/index.html','w').write(idx)

# ---------------- charter guide ----------------
T=[
("National bank","OCC charters; FDIC insures; Fed member","y","y","y","no","Takes deposits and lends nationwide under one federal rulebook that overrides many state licensing laws.","One regulator for the bank, nationwide reach, direct payment access.","High capital, a strict three-year business plan at the start, and the parent becomes a Fed-supervised holding company.","Fintechs tired of renting a partner bank: Dave, Mercury, Nubank, Revolut, Upstart."),
("State bank","State charters; the Fed or the FDIC supervises","y","y","y","no","Same core powers as a national bank, under state law.","Closer relationship with a state regulator, often lower exam fees.","Some activities need state-by-state licenses, and it gets less preemption than a national bank.","Community startups: Bank of St. George, TriCoast Bank, Aspira Bank."),
("Federal credit union","NCUA charters, supervises and insures","y","Caps on business loans","y","no","A member-owned, not-for-profit cooperative serving a defined field of membership.","Exempt from federal income tax and built for a community or group.","Can't raise outside equity, so capital comes from earnings, and members must share a common bond.","Community and affinity groups: Accion Opportunity FCU, All Peoples United FCU."),
("State credit union","State charters; the NCUA usually insures","y","Caps on business loans","y","no","A credit union under state law, with powers that vary by state.","Some states allow broader powers than federal rules.","Same capital limits as federal credit unions; a few states allow private deposit insurance.","Groups that want a state regulator or state-specific powers."),
("Industrial loan company (ILC)","Utah or Nevada charters; FDIC insures","No checking accounts once over $100M in assets","y","y","y","A state bank whose parent company is exempt from the Bank Holding Company Act.","A carmaker, retailer or fintech can own a bank without the Fed supervising the parent.","FDIC approval has been slow and politically contested, and the parent signs capital and liquidity pledges.","Auto lenders and fintechs: GM, Ford, Stellantis, PayPal, Klarna, Edward Jones, OneMain."),
("National trust bank","OCC charters and supervises; no FDIC insurance","no","no","Case by case","y","A limited-purpose bank for custody and fiduciary work, including digital assets.","One federal license instead of many state trust and money transmitter licenses, with no FDIC application.","Can't take regular deposits or lend, and a Fed account is not guaranteed.","Crypto and payments firms: Coinbase, Ripple, Circle, Kraken, Robinhood, Ramp."),
("Wyoming SPDI","Wyoming Division of Banking; no FDIC insurance","Uninsured, fully reserved","no","Case by case","y","A Wyoming bank that takes deposits but must hold 100% liquid reserves against them, and can hold digital assets for customers.","Crypto-friendly state law and real deposit-taking without FDIC insurance.","It can't lend out customer deposits, and the Fed denied Custodia's bid for a master account, which a court upheld.","Early crypto banks, such as Kraken and Custodia in 2020."),
("Stablecoin issuer (GENIUS Act)","OCC licenses federal issuers; states license smaller ones","no","no","Not settled","Restricted","A license to issue payment stablecoins backed one for one by reserves.","A clear federal path for issuing dollar stablecoins.","Narrow by design, with no lending and strict reserve and disclosure rules.","Stablecoin issuers. The OCC began taking applications in December 2026."),
]
def cell(v):
    return {'y':'<span class="y">Yes</span>','no':'<span class="no">No</span>'}.get(v,f'<span class="lim">{v}</span>')
mx=''.join(f'<tr><td><b>{t[0]}</b></td><td>{cell(t[2])}</td><td>{cell(t[3])}</td><td>{cell(t[4])}</td><td>{cell(t[5])}</td></tr>' for t in T)
cards=''.join(f'<div class="type"><h3>{t[0]}</h3><div class="who">{t[1]}</div><p>{t[6]}</p><p><b>Pros:</b> {t[7]}</p><p><b>Cons:</b> {t[8]}</p><p><b>Who picks it:</b> {t[9]}</p></div>' for t in T)
g=head('Bank charter guide','A plain-language guide to U.S. bank charters: national banks, state banks, credit unions, industrial loan companies, national trust banks, Wyoming SPDIs and stablecoin issuers, with pros and cons of each.','../',
 'A plain-language guide comparing U.S. bank and credit union charter types. Visitors see a yes or no comparison of deposits, lending, Federal Reserve access and ownership, then a card for each charter with pros, cons and who picks it. Black with white text and blue links, matching his other report sites, like an explainer page in a newspaper.',path='charter-types/')+bar('../','Charter guide')+f'''<main>
<div class="hero"><div class="wrap">
<p class="eyebrow">Charter guide</p>
<h1>Eight ways to become a bank, and what each one lets you do</h1>
<p class="lede">The charter decides who supervises you, whether you can take insured deposits and make loans, and whether a commercial company can own you.</p>
</div></div>
<section><div class="wrap">
<h2>The short version</h2>
<table class="stack"><thead><tr><th>Charter</th><th>Insured deposits</th><th>Lending</th><th>Fed account</th><th>Commercial owner</th></tr></thead><tbody>{mx}</tbody></table>
<p class="note">Fed account means direct access to a Federal Reserve master account and its payment services. Case by case means the charter can apply and the Reserve Bank decides.</p>
</div></section>
<section class="alt"><div class="wrap">
<h2>Each charter in plain terms</h2>
<div class="types">{cards}</div>
<p class="note" style="margin-top:20px">See who is applying for each one in the <a href="../index.html">applications list</a>.</p>
</div></section>
</main>
'''+foot('../')+'</body>\n</html>\n'
os.makedirs(S+'/charter-types',exist_ok=True)
open(S+'/charter-types/index.html','w').write(g)


# ---------------- changes ----------------
import html as _h
_ch=json.load(open(S+'/data/changes.json'))['changes']
_days={}
for c in _ch: _days.setdefault(c['date'],[]).append(c)
_items=''.join(f'<section class="day" aria-labelledby="d{d}"><h2 id="d{d}">{datetime.date.fromisoformat(d).strftime("%b %-d, %Y")} <span class="ct">{len(cs)} change{"s" if len(cs)!=1 else ""}</span></h2><ul class="chg">'+''.join(f'<li><span class="ar">{_h.escape(c["kind"])}</span><span>{_h.escape(c["text"])}</span></li>' for c in cs)+'</ul></section>' for d,cs in _days.items())
cp=head('Changes to this site','Every change to the U.S. Bank Charter Applications site, by date, from new reports and data updates down to design and typography.','../',
 'A plain log of every change made to the U.S. Bank Charter Applications site, newest first, grouped by date. Each line has a short label such as Added, Data or Design and one sentence saying what changed. Black with white text and blue links, matching his other report sites, like a newspaper corrections column.',path='changes/')+bar('../','')+f'''<main>
<div class="hero"><div class="wrap">
<h1>Change log</h1>
<p class="lede">Every change to this site, newest first: new reports, data updates, fixes and design changes, down to typography. Dates are Eastern time.</p>
</div></div>
<section><div class="wrap changes">{_items}
<p class="note">This log is also a <a href="../data/changes.json">data file</a>.</p>
</div></section>
</main>
'''+foot('../')+'</body>\n</html>\n'
os.makedirs(S+'/changes',exist_ok=True)
open(S+'/changes/index.html','w').write(cp)
# ---------------- shared top and footer on every report page ----------------
import re as _re
for _r in json.load(open(S+'/reports.json')):
    _p=f"{S}/{_r['year']}/{_r['slug']}/index.html"
    _t=open(_p).read()
    _t=_re.sub(r'<!-- site:top -->.*?<!-- /site:top -->','<!-- site:top -->'+bar('../../','').rstrip('\n')+'<!-- /site:top -->',_t,flags=_re.S)
    _t=_re.sub(r'<!-- site:foot -->.*?<!-- /site:foot -->',lambda m:'<!-- site:foot -->'+foot('../../').rstrip('\n')+'<!-- /site:foot -->',_t,flags=_re.S)
    open(_p,'w').write(_t)
print('built index.html, charter-types/index.html, changes/index.html and the shared top and footer of each report')
