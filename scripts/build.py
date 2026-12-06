#!/usr/bin/env python3
"""Build the static C3PH website from centrally maintained content. Python 3, no packages."""
from pathlib import Path
from html import escape as esc
from urllib.parse import quote
import json
import shutil
import sys
from atlas_design import build_visual_assets
from funding_page import render_funding
from mockup_design import render_home, adapt_body

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / 'content/site.json').read_text(encoding="utf-8"))
BASE = 'https://c3ph.online/'
EMAIL = 'c3phteam@houstonmethodist.org'

def e(value): return esc(str(value), quote=True)
def mail(subject): return f'mailto:{EMAIL}?subject={quote(subject)}'
def arrow(): return '<span aria-hidden="true">↗</span>'
def link(url, label, cls='text-link'):
    external = ' target="_blank" rel="noopener noreferrer"' if url.startswith('https://') else ''
    return f'<a class="{cls}" href="{e(url)}"{external}>{e(label)} {arrow()}</a>'
def section_head(label, title, text='', url='', action='Explore all'):
    return f'<div class="section-head"><div><span class="eyebrow">{e(label)}</span><h2>{e(title)}</h2>{f"<p>{e(text)}</p>" if text else ""}</div>{link(url,action) if url else ""}</div>'
def cta():
    return f'''<section class="section contact-editorial"><div class="wrap"><div class="cta-panel"><div><span class="eyebrow">The next question starts here</span><h2>What could we<br>see together?</h2><p>Bring a clinical question, a computational approach, or a new perspective. Explore collaborative research and training with C3PH.</p></div><div><div class="actions">{link('collaborations.html','Start a conversation','button')}{link('collaborations.html#training','Training inquiries','button secondary')}</div></div></div></div></section>'''

NAV = [('index.html','Home'),('focus-areas.html','Research'),('projects.html','Projects'),('publications.html','Publications'),('funding.html','Funding'),('team.html','Team'),('resources.html','Resources'),('news.html','News')]
def page(path, title, description, body):
    body = adapt_body(path, body, DATA, link)
    nav = ''.join(f'<a href="{url}"'+(' aria-current="page"' if path==url or (path.startswith('project-') and url=='projects.html') else '')+f'>{label}</a>' for url,label in NAV)
    canonical = BASE + path
    page_styles = '<link rel="stylesheet" href="assets/funding.css">' if path == 'funding.html' else ''
    if path == 'index.html': page_styles += '<link rel="stylesheet" href="assets/social.css"><script src="assets/social.js" defer></script>'
    markup = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | C3PH</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#142329"><link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:site_name" content="C3PH"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}assets/social-card.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{BASE}assets/social-card.png"><link rel="icon" href="assets/c3ph-heart-orange.png" type="image/png"><link rel="apple-touch-icon" href="assets/c3ph-heart-orange.png"><link rel="preload" href="assets/fonts/space-grotesk.ttf" as="font" type="font/ttf" crossorigin><link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/atlas.css"><link rel="stylesheet" href="assets/mockup.css?v=20261205-team">{page_styles}<script src="assets/site.js?v=20261205-team" defer></script><script src="assets/atlas.js" defer></script><script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@type':'ResearchOrganization','name':'Center for Cardiovascular Computational and Precision Health','alternateName':'C3PH','url':BASE,'email':EMAIL,'parentOrganization':{'@type':'Organization','name':'Houston Methodist DeBakey Heart & Vascular Center'}},ensure_ascii=False)}</script></head>
<body class="page-{path.removesuffix('.html')}"><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap nav-shell"><a class="brand" href="index.html" aria-label="C3PH home"><span class="brand-identity"><img class="brand-symbol" src="assets/c3ph-heart-orange.png" width="1254" height="1254" alt="" decoding="async"><span class="wordmark">C<span class="wordmark-three">3</span>PH</span></span><span class="institution-mark">HOUSTON METHODIST<br><span>DeBakey Heart &amp; Vascular Center</span></span></a><button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button><nav class="nav-links" id="site-nav" aria-label="Main navigation">{nav}<a class="nav-cta" href="collaborations.html"{ ' aria-current="page"' if path=='collaborations.html' else ''}>Collaborate {arrow()}</a></nav></div></header><noscript><style>@media(min-width:0px){{.nav-links{{display:flex;position:static;box-shadow:none;max-height:none}}.nav-shell{{flex-wrap:wrap}}.menu-button{{display:none}}}}</style></noscript>
<main id="main">{body}</main>
<footer class="site-footer"><div class="wrap"><div class="footer-grid"><div><a class="brand" href="index.html" aria-label="C3PH home"><span class="brand-identity"><img class="brand-symbol" src="assets/c3ph-heart-orange.png" width="1254" height="1254" alt="" decoding="async"><span class="wordmark">C<span class="wordmark-three">3</span>PH</span></span></a><p>Center for Cardiovascular Computational and Precision Health<br>Houston Methodist DeBakey Heart &amp; Vascular Center<br>Houston, Texas</p></div><div class="footer-links"><h3>Discover</h3><a href="focus-areas.html">Research programs</a><a href="projects.html">Project portfolio</a><a href="publications.html">Selected publications</a><a href="funding.html">Research funding</a><a href="patents.html">Patents &amp; translation</a><a href="resources.html#ecosystem">Data ecosystem</a></div><div class="footer-links"><h3>Connect</h3><a href="team.html">Meet our team</a><a href="collaborations.html">Research collaborations</a><a href="collaborations.html#training">Training inquiries</a><a href="news.html">Research highlights</a><a href="mailto:{EMAIL}">{EMAIL}</a></div></div><div class="footer-bottom"><span>© <span data-current-year>2026</span> C3PH. All rights reserved.</span><span>Computational discovery for precision cardiovascular health.</span></div></div></footer></body></html>'''
    (ROOT / path).write_text(markup.replace("><", ">\n<")+"\n")

def intro(label, title, description, breadcrumb=''):
    return f'<section class="page-hero"><div class="wrap">{f"<div class=breadcrumbs>{breadcrumb}</div>" if breadcrumb else ""}<span class="eyebrow">{e(label)}</span><h1>{e(title)}</h1><p class="lead">{e(description)}</p></div></section>'

PROGRAMS = DATA["programs"]
PROJECTS = DATA["projects"]

def project_card(project):
    pub=DATA['publications'][project['pub']]
    return f'''<article class="story-card"><a class="story-art" href="project-{project['id']}.html" tabindex="-1" aria-hidden="true"><img src="assets/{project['art']}.svg" width="600" height="320" alt="" loading="lazy" decoding="async"></a><div class="story-body"><span class="label">{e(project['topic'])}</span><h3><a href="project-{project['id']}.html">{e(project['title'])}</a></h3><p>{e(project['summary'])}</p>{link('project-'+project['id']+'.html','Explore the study')}<span class="journal-note">{e(pub['journal'])} · {pub['year']}</span></div></article>'''

def programs():
    return '<div class="program-grid">'+''.join(f'<a class="program" href="focus-areas.html#{pid}"><span class="program-number">0{i+1}</span><h3>{e(title)} <span aria-hidden="true">↗</span></h3><p>{e(desc)}</p></a>' for i,(pid,title,desc,_) in enumerate(PROGRAMS))+'</div>'

METRICS=DATA["metrics"]
def metrics():
    return '<div class="metrics">'+''.join(f'<div class="metric"><strong>{n}</strong><span>{label}</span></div>' for n,label in METRICS)+'</div>'

def news_rows():
    items=[('ECG-GPT evaluated across international settings','A collaborative study of diagnostic text generation from ECG images.','project-ecg-gpt.html'),('Looking beyond the coronary calcium score','Cardiac chamber ratios and heart failure risk in MESA.','project-ct-heart-failure.html'),('Transportation noise and incident diabetes','Environmental epidemiology meets cardiometabolic prevention.','project-transportation-noise.html')]
    return ''.join(f'<a class="news-row" href="{url}"><time datetime="2026">2026</time><div><h3>{e(title)}</h3><p>{e(desc)}</p></div><span class="news-arrow" aria-hidden="true">↗</span></a>' for title,desc,url in items)

def home():
    page('index.html','A new view of prevention','C3PH at Houston Methodist connects imaging, ECGs, health records, and environmental data to advance precision cardiovascular health.',render_home(DATA,link,section_head,cta))


def slug(name): return name.split(',')[0].lower().replace(' ','-')

def team():
    cards=[]
    for m in DATA['team']:
        cards.append(f'<article class="person" id="{slug(m["name"])}"><img src="{m["image"]}" width="400" height="364" alt="{e(m["name"])}" loading="lazy" decoding="async"><div class="person-body"><h3>{e(m["name"])}</h3><p class="role">{e(m["role"])}</p><details><summary>About {e(m["name"].split(",")[0])}</summary><p>{e(m["bio"])}</p><div class="pills">'+''.join(f'<span class="pill">{e(t)}</span>' for t in m['tags'])+'</div></details></div></article>')
    page('team.html','Our team','Meet the clinicians, scientists, engineers, and fellows advancing computational and precision cardiovascular health at C3PH.',intro('People','Interdisciplinary by design.','Meet the investigators, scientists, engineers, fellows, and systems experts behind our research.')+f'<section class="section"><div class="wrap"><h2 class="sr-only">Investigators, scientists, engineers, and fellows</h2><div class="team-grid">{"".join(cards)}</div></div></section>'+cta())

def publications():
    from publications_page import render_publications
    bibliography=json.loads((ROOT / 'content/pubmed.json').read_text(encoding='utf-8'))
    page('publications.html','Publications since 2023','Explore team PubMed publications since 2023, with annual publication counts, search, and year filters.',render_publications(bibliography,link))


def projects():
    page('projects.html','Project portfolio','Explore published collaborative studies from C3PH investigators in ECG AI, CT phenotyping, retinal imaging, aging, and environmental health.',intro('Project portfolio','Clinical questions. Computational answers.','Explore selected published studies and collaborative research involving C3PH investigators. Each spotlight links to its source publication.')+f'<section class="section"><div class="wrap"><div class="grid-3">{"".join(project_card(p) for p in PROJECTS)}</div><p class="provenance">Study spotlights describe published research. Clinical implementation is a separate stage of evaluation.</p></div></section>'+cta())
    for p in PROJECTS:
        pub=DATA['publications'][p['pub']]
        body=intro(p['topic'],p['title'],p['summary'],'<a href="projects.html">Project portfolio</a> / '+e(p['short']))+f'''<section class="section"><div class="wrap detail-layout"><article class="detail-copy"><img class="large-art" src="assets/{p['art']}.svg" width="600" height="320" alt="Conceptual illustration of {e(p['topic'])}" decoding="async"><h2>The clinical question</h2><p>{e(p['problem'])}</p><h2>The approach</h2><p>{e(p['approach'])}</p><h2>What the study adds</h2><p>{e(p['finding'])}</p><h2>The next question</h2><p>{e(p['question'])}</p><div class="callout"><p>Explore the source publication for study design, estimates, limitations, and full author contributions.</p></div>{link('projects.html','Back to all projects')}</article><aside class="study-info" aria-label="Study details"><span class="status">{e(p['status'])}</span><dl><dt>Research area</dt><dd>{e(p['topic'])}</dd><dt>Selected investigators</dt><dd>{e(p['contributors'])}</dd><dt>Publication</dt><dd>{e(pub['journal'])}, {pub['year']}</dd></dl>{link(pub['url'],'Read the publication','button')}<div class="actions">{link(mail('Research collaboration: '+p['short']),'Discuss this research')}</div></aside></div></section>'''
        page('project-'+p['id']+'.html',p['short'],p['summary'],body)

def focus():
    content=''
    for i,(pid,title,desc,bullets) in enumerate(PROGRAMS):
        content+=f'<article class="focus-detail" id="{pid}"><span class="program-number">0{i+1}</span><div><h2>{e(title)}</h2><div class="pills"><a class="text-link" href="projects.html">Related studies ↗</a></div></div><div><p>{e(desc)}</p><ul>'+''.join(f'<li>{e(b)}</li>' for b in bullets)+'</ul></div></article>'
    diseases=[('ascvd','Atherosclerotic disease'),('diabetes','Diabetes'),('dementia','Dementia & brain health'),('liver','Metabolic liver disease'),('adiposity','Adiposity & body composition'),('ckd','Chronic kidney disease')]
    body=intro('Research programs','Connecting biology, signals, place, and outcomes.','Our interconnected programs bring computational methods to questions in cardiovascular, cardiometabolic, and aging-related health.')+f'<section class="section"><div class="wrap">{content}</div></section><section class="section soft"><div class="wrap">{section_head("Disease areas","A connected view of health.","Research spans cardiovascular disease and its broader cardiometabolic and environmental context.")}<div class="disease-grid">'+''.join(f'<article class="disease"><img src="images/disease-{pid}.jpg" width="58" height="58" alt="" loading="lazy"><h3>{title}</h3></article>' for pid,title in diseases)+'</div></div></section>'+cta()
    page('focus-areas.html','Research programs','Explore C3PH programs in imaging AI, EHR analytics, exposome science, ECG AI, precision prevention, and implementation.',body)

def collaborations():
    pathways=[('Clinicians & investigators','Bring a clinical question or a proposal for collaborative analysis, method development, or external validation.','Research collaboration inquiry'),('Engineering & data science teams','Discuss multimodal modeling, clinical phenotyping, computational imaging, or research infrastructure.','Computational research collaboration'),('Health systems & industry','Explore multicenter evaluation, clinical translation research, and technology development.','Translation and partnership inquiry')]
    cards=''.join(f'<article class="card"><span class="label">0{i+1}</span><h3>{title}</h3><p>{desc}</p>{link(mail(subject),"Contact the team")}</article>' for i,(title,desc,subject) in enumerate(pathways))
    body=intro('Collaborate','Good research starts with a conversation.','C3PH welcomes clinicians, scientists, engineers, health systems, community partners, and industry teams working toward better cardiovascular health.')+f'''<section class="section"><div class="wrap">{section_head('Find your pathway','Build the next study together.')}<div class="grid-3">{cards}</div></div></section><section class="section soft"><div class="wrap translation"><div><span class="eyebrow">Starting a collaboration</span><h2>Tell us what you want to understand.</h2><p>Share a brief overview so the team can identify the relevant expertise and discuss feasibility.</p><a class="contact-address" href="mailto:{EMAIL}">{EMAIL}</a></div><div class="card"><h3>Helpful details to include</h3><ul class="question-list"><li>Your research question and intended clinical or population benefit.</li><li>Your institution, collaborators, and relevant methods or data.</li><li>The expertise or validation support you are seeking.</li><li>Your proposed timeline and funding context, if available.</li></ul><p class="provenance">Describe data at a high level. Do not send patient-level or confidential information by email.</p></div></div></section><section class="section" id="training"><div class="wrap translation"><div><span class="eyebrow">Students, fellows &amp; postdocs</span><h2>Learn at the intersection of medicine and computation.</h2><p class="lead">Explore mentorship in clinical research, data science, imaging AI, environmental health, and outcomes research.</p>{link('team.html','Find relevant expertise')}</div><div class="card"><h3>Training inquiries</h3><p>Contact the team to discuss current availability. Include your CV, training stage, research interests, relevant experience, and anticipated dates.</p>{link(mail('C3PH training and mentorship inquiry'),'Ask about training','button')}<p class="provenance">Availability depends on current projects and mentorship capacity.</p></div></div></section><section class="section soft"><div class="wrap">{section_head('Across institutions','Collaborative science. Shared expertise.','C3PH investigators work with academic collaborators across clinical medicine, engineering, and population health.')}<div class="grid-3"><article class="card"><h3>Houston Methodist</h3><p>Clinical medicine, cardiovascular prevention, imaging, computational research, and outcomes.</p></article><article class="card"><h3>Case Western Reserve University</h3><p>Collaborative imaging, computational methods, and translational technology research.</p></article><article class="card"><h3>Emory University</h3><p>Collaborative computational imaging, retinal phenotyping, and AI research.</p></article></div><p class="provenance">Selected academic collaborations represented in investigator publications and technology records.</p></div></section>'''
    page('collaborations.html','Collaborate & train with C3PH','Explore research collaborations, translation inquiries, and training pathways with C3PH at Houston Methodist.',body)

def resources():
    rows=''.join(f'<tr><td>{label}</td><td>{number}</td><td>{unit}</td></tr>' for (number,label),unit in zip(METRICS,['Patients represented in longitudinal clinical records','ECG records','Cardiac CT studies','Cardiac MRI studies','Echocardiographic studies','Retinal scans']))
    resources=[('Research publications','Browse published methods, study designs, validation results, and source references.','publications.html','Browse publications'),('Study portfolio','Explore clinical questions, research approaches, investigators, and linked papers.','projects.html','Explore studies'),('Software, protocols & methods','Ask the team about study-specific code, protocols, and sharing arrangements. Availability varies by project.',mail('C3PH software, methods, or protocol inquiry'),'Ask about resources'),('Patents & translation','Explore selected technology areas and public intellectual property records.','patents.html','View technology portfolio')]
    body=intro('Resources & capabilities','A foundation for collaborative discovery.','Explore the research ecosystem, computational capabilities, and pathways to published methods and study-specific resources.')+f'<section class="section"><div class="wrap"><h2 class="sr-only">Research resources</h2><div class="resource-list">'+''.join(f'<article class="card"><div><h3>{title}</h3><p>{desc}</p></div>{link(url,label)}</article>' for title,desc,url,label in resources)+f'''</div></div></section><section class="section soft" id="ecosystem"><div class="wrap">{section_head('Data ecosystem','Large-scale, multimodal research holdings.','Clinical records, imaging, ECGs, and environmental linkage support complementary perspectives on health and disease.')}<div class="table-scroll"><table class="data-table"><caption>Approximate center-reported inventory</caption><thead><tr><th scope="col">Modality</th><th scope="col">Reported volume</th><th scope="col">Unit</th></tr></thead><tbody>{rows}</tbody></table></div><p class="provenance">Source: figures reported on the existing C3PH website, accessed October 22, 2026. Counts are approximate and may overlap across modalities; they do not represent a fully paired multimodal cohort. Study-specific availability is assessed during collaboration planning.</p></div></section><section class="section" id="platform"><div class="wrap">{section_head('Computational platform','From secure analysis to rigorous evaluation.','The C3PH computational ecosystem supports harmonization, phenotyping, model development, validation, and clinical translation research.')}<div class="grid-3"><article class="card"><h3>Data engineering</h3><p>Clinical data harmonization, imaging pipelines, cohort development, and geospatial linkage.</p></article><article class="card"><h3>Model development</h3><p>Deep learning, foundation models, natural language processing, radiomics, and multimodal modeling.</p></article><article class="card"><h3>Evaluation &amp; translation</h3><p>External validation, robustness and equity assessment, outcomes research, and clinical workflow evaluation.</p></article></div><div class="callout"><p>Contact C3PH to discuss feasibility, approvals, data access requirements, and study-specific collaboration arrangements.</p></div></div></section>'''+cta()
    page('resources.html','Resources & data ecosystem','Explore C3PH research holdings, computational capabilities, publications, protocols, and collaboration resources.',body)

def news():
    page('news.html','Research highlights','Recent published research involving C3PH investigators across ECG AI, CT imaging, and environmental health.',intro('Research highlights','Ideas moving cardiovascular science forward.','Explore recent publications and collaborative studies involving C3PH investigators.')+f'<section class="section"><div class="wrap">{news_rows()}<p class="provenance">Years refer to publication years. These highlights summarize published research.</p><div class="actions">{link("publications.html","Browse all selected publications","button secondary")}</div></div></section>'+cta())

def patents():
    cards=''
    for p in DATA['patents']:
        record=p.get('record')
        metadata=f'<p class="patent-meta">{e(record["id"])} · {e(record["type"])} · {e(record["date"])}</p>' if record else '<p class="patent-meta">Translational technology area</p>'
        action=link(record['url'],'View public patent record') if record else link(mail('Technology record inquiry: '+p['title']),'Ask about this technology')
        cards+=f'<article class="card"><h2>{e(p["title"])}</h2>{metadata}<p>{e(p["summary"])}</p><div class="pills">'+''.join(f'<span class="pill">{e(t)}</span>' for t in p['tags'])+f'</div><div class="actions">{action}</div></article>'
    body=intro('Patents & translation','Turning computational ideas into technologies.','Selected intellectual property and translational technology areas involving C3PH investigators and academic collaborators.')+f'<section class="section"><div class="wrap"><div class="patent-list">{cards}</div><p class="provenance">Linked identifiers distinguish granted patent publications from published applications. Publication type is not a statement of current enforceability or licensing availability. Records reviewed October 22, 2026; rights and licensing are handled by the relevant institutions.</p></div></section><section class="section soft"><div class="wrap translation"><div><span class="eyebrow">Technology partnerships</span><h2>Explore the path to translation.</h2><p>Discuss research collaborations, validation studies, and technology-specific inquiries with C3PH.</p></div><div>{link(mail('C3PH translation or licensing inquiry'),'Contact the team','button')}</div></div></section>'
    page('patents.html','Patents & translation','Explore selected C3PH investigator technology areas and linked patent records in computational imaging, risk prediction, and clinical AI.',body)

def assets():
    dest=ROOT/'assets'
    dest.mkdir(exist_ok=True)
    def svg(body): return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 320"><defs><pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#ffffff" stroke-opacity=".045"/></pattern><radialGradient id="glow"><stop stop-color="#21747a"/><stop offset="1" stop-color="#0b2a45"/></radialGradient></defs><rect width="600" height="320" fill="url(#glow)"/><rect width="600" height="320" fill="url(#grid)"/>'+body+'</svg>'
    ecg='<g stroke="#71d6bd" fill="none" stroke-width="3" stroke-linejoin="round"><path d="M45 110h65l12-8 15 16 18-64 18 118 15-62h40l12-8 15 16 18-64 18 118 15-62h65l12-8 15 16 18-64 18 118 15-62h65"/><path opacity=".4" d="M45 220h65l12-8 15 16 18-38 18 65 15-35h40l12-8 15 16 18-38 18 65 15-35h65l12-8 15 16 18-38 18 65 15-35h65"/></g>'
    ct='<g fill="none"><ellipse cx="300" cy="160" rx="137" ry="122" stroke="#9bb2c2" stroke-width="2"/><ellipse cx="300" cy="160" rx="116" ry="102" fill="#193d55" stroke="#89a7b6"/><path d="M301 86c-38-26-81 14-62 56l62 87c22-34 56-62 65-91 14-44-33-70-65-52Z" fill="#195b6b" stroke="#70d8bb" stroke-width="3"/><path d="M301 98v112M256 126l84 48M265 174l72-51" stroke="#9ec7c6" opacity=".6"/><circle cx="300" cy="160" r="151" stroke="#4a8c98" stroke-dasharray="4 12"/><path d="M80 160h60m320 0h60M300 5v25m0 260v25" stroke="#70d8bb"/></g>'
    retina='<g fill="none" stroke-linecap="round"><circle cx="300" cy="160" r="125" fill="#143c52" stroke="#418391"/><circle cx="273" cy="160" r="15" fill="#c3e4d2" stroke="#71d6bd"/><g stroke="#71d6bd" stroke-width="3"><path d="M273 160c19-38 41-59 95-76m-95 76c27-11 67-13 125 8m-125-8c23 48 56 63 95 78m-95-78c-35-25-58-42-58-72m58 72c-35 15-44 45-46 79"/><path d="m310 110 8-35m14 24 34 13m-24 57 22 30m-52-2-6 43m-65-101-28 12m27-32-2-25" stroke-width="2"/></g><circle cx="300" cy="160" r="144" stroke="#4a8c98" stroke-dasharray="4 12"/></g>'
    environment='<g stroke="#577f93" stroke-width="1" fill="none"><path d="M60 60h480M60 110h480M60 160h480M60 210h480M60 260h480M100 30v260M180 30v260M260 30v260M340 30v260M420 30v260M500 30v260"/><path d="M60 240C200 30 310 300 540 70" stroke="#71d6bd" stroke-width="5"/><path d="M100 40c90 160 240 10 350 240" stroke="#88bed1" stroke-width="3"/></g><g fill="#71d6bd"><circle cx="180" cy="158" r="22" opacity=".25"/><circle cx="180" cy="158" r="7"/><circle cx="350" cy="181" r="24" opacity=".25"/><circle cx="350" cy="181" r="7"/><circle cx="450" cy="137" r="20" opacity=".25"/><circle cx="450" cy="137" r="7"/></g>'
    ehr='<g fill="none" stroke="#466d82"><path d="M70 65v185h460M70 205h460M70 155h460M70 105h460"/></g><path d="m85 215 65-25 65 10 65-65 65 10 65-50 65-25" fill="none" stroke="#71d6bd" stroke-width="4"/><g fill="#71d6bd">'+''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x,y in [(85,215),(150,190),(215,200),(280,135),(345,145),(410,95),(475,70)])+'</g><path d="m85 220 65-10 65-10 65-20 65 3 65-25 65 5" fill="none" stroke="#82b7d0" stroke-width="2" stroke-dasharray="5 7"/>'
    for name,art in [('ecg',ecg),('ct',ct),('retina',retina),('environment',environment),('ehr',ehr)]: (dest/(name+'.svg')).write_text(svg(art))
    discovery='''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 660 520"><defs><radialGradient id="g"><stop stop-color="#195268"/><stop offset="1" stop-color="#09233d"/></radialGradient><pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#5a8d9b" opacity=".22"/></pattern></defs><rect width="660" height="520" rx="20" fill="url(#g)"/><rect width="660" height="520" rx="20" fill="url(#dots)"/><g font-family="Arial,sans-serif"><text x="34" y="40" fill="#8bbaaF" font-size="10" letter-spacing="2.4">A MORE COMPLETE PICTURE</text><g stroke="#6094a3" stroke-opacity=".6" fill="none"><circle cx="330" cy="250" r="129" stroke-dasharray="3 8"/><path d="M171 148q70 0 110 72M489 148q-70 0-110 72M171 354q70 0 110-72M489 354q-70 0-110-72" stroke-width="2"/></g><g fill="#123950" stroke="#44697c"><rect x="45" y="89" width="158" height="115" rx="12"/><rect x="457" y="89" width="158" height="115" rx="12"/><rect x="45" y="297" width="158" height="115" rx="12"/><rect x="457" y="297" width="158" height="115" rx="12"/></g><g fill="#c1d6df" font-size="10" letter-spacing="1.4"><text x="62" y="113">IMAGING</text><text x="474" y="113">ECG &amp; SIGNALS</text><text x="62" y="322">HEALTH RECORDS</text><text x="474" y="322">ENVIRONMENT</text></g><g fill="none" stroke="#8ed5c3"><ellipse cx="124" cy="158" rx="35" ry="26"/><path d="M124 141c-16-12-31 6-14 24l14 11 14-11c17-18 2-36-14-24Z"/><path d="M474 159h23l7-6 10 13 10-37 11 62 11-32h45" stroke-width="2"/><path d="M63 378h122M63 362h122M63 347h122" stroke="#3e6278"/><path d="m66 382 23-13 19 3 18-22 22 8 33-20" stroke-width="2"/><path d="M477 342h118m-118 22h118m-118 22h118m-100-57v66m24-66v66m24-66v66m24-66v66" stroke="#426e7e"/><path d="M477 385c30-65 62 15 118-47" stroke-width="2"/></g><circle cx="330" cy="250" r="88" fill="#0d314a" stroke="#74c8b2" stroke-width="1.5"/><circle cx="330" cy="250" r="74" fill="none" stroke="#335d71"/><g fill="#8bd8c3"><circle cx="306" cy="221" r="5"/><circle cx="353" cy="221" r="5"/><circle cx="330" cy="247" r="7"/><circle cx="300" cy="269" r="4"/><circle cx="360" cy="269" r="4"/></g><g stroke="#73bcae" stroke-width="1.5" fill="none"><path d="m306 221 24 26 23-26m-23 26-30 22m30-22 30 22m-54-48h47m-53 48h60"/></g><text x="330" y="300" fill="#e6f4f1" text-anchor="middle" font-size="12" letter-spacing="1.6">MULTIMODAL AI</text><path d="M330 339v100" stroke="#71c5af"/><g fill="#b7ded3" font-size="10" letter-spacing="1.8" text-anchor="middle"><text x="330" y="465">DETECT · PREDICT · PREVENT</text></g></g></svg>'''
    (dest/'discovery.svg').write_text(discovery)

def funding():
    data = json.loads((ROOT / 'content/funding.json').read_text(encoding="utf-8"))
    page('funding.html', 'Research funding', 'Explore selected NIH and PCORI research support involving C3PH investigators Sadeer Al-Kindi and Khurram Nasir, with award records and source links.', render_funding(data, link))


def build():
    assets()
    build_visual_assets(ROOT)
    for name in ("atlas-heart", "ecg", "ct", "retina", "environment", "ehr"):
        art = ROOT / "assets" / (name + ".svg")
        text = art.read_text(encoding="utf-8")
        for old,new in {"#e9815c":"#2494ba", "#e88c69":"#2494ba", "#e4e1d7":"#edf5f8", "#36413f":"#142329"}.items(): text=text.replace(old,new)
        art.write_text(text)
    home();team();publications();projects();focus();collaborations();resources();news();patents();funding()
    paths=['index.html','focus-areas.html','projects.html','publications.html','funding.html','team.html','resources.html','news.html','collaborations.html','patents.html']+['project-'+p['id']+'.html' for p in PROJECTS]
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{p}</loc></url>' for p in paths)+'</urlset>')
    (ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'sitemap.xml\n')
    print(f'Built {len(paths)} pages from content/site.json')

if __name__=='__main__':
    build()
    if '--dist' in sys.argv:
        destination=ROOT/'dist'
        destination.mkdir(exist_ok=True)
        for source in ROOT.glob('*.html'): shutil.copy2(source,destination/source.name)
        for folder in ('assets','images'):
            shutil.copytree(ROOT/folder,destination/folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.gif'))
        for name in ('robots.txt','sitemap.xml'): shutil.copy2(ROOT/name,destination/name)
        print('Staged clean static assets in dist/')
