"""Responsive templates adapted from the supplied C3PH page mockups."""
from html import escape as e
import re

def masthead(title, links):
    return '<section class="mock-masthead"><div class="wrap"><h1>'+e(title)+'</h1><nav aria-label="On this page">'+''.join(f'<a href="{url}">{label}</a>' for url,label in links)+'</nav></div></section>'

def section(label,title,body,cls='',id=''):
    return f'<section class="section {cls}"'+(f' id="{id}"' if id else '')+f'><div class="wrap"><span class="eyebrow">{label}</span><h2>{title}</h2>{body}</div></section>'

def publication_rows(data):
    return ''.join(f'<article class="mock-publication"><h3><a href="{e(p["url"])}" target="_blank" rel="noopener noreferrer">{e(p["title"])}</a></h3><p>{e(p["authors"])}<br><strong>{e(p["journal"])} Â· {p["year"]}</strong></p></article>' for p in data['publications'])

def featured(data):
    return '<div class="grid-3 mock-featured">'+''.join(f'<article><a href="project-{p["id"]}.html"><img src="assets/{p["art"]}.svg" width="600" height="320" alt="" loading="lazy"><h3>{e(p["title"])}</h3></a><p>{e(p["summary"])}</p></article>' for p in data['projects'][:3])+'</div>'

def render_home(data,link,head,cta):
    people=''.join(f'<article><img src="{m["image"]}" width="400" height="400" alt="{e(m["name"])}" loading="lazy"><p class="role">{e(m["role"])}</p><h3>{e(m["name"])}</h3></article>' for m in data['team'][:2])
    programs=''.join(f'<article><h3><a href="focus-areas.html#{pid}">{e(title)}</a></h3><p>{e(desc)}</p></article>' for pid,title,desc,_ in data['programs'])
    return f'''<section class="mock-hero"><div class="wrap"><div class="mock-hero-grid"><div><span class="eyebrow">Center for Cardiovascular Computational &amp; Precision Health</span><h1>A new view<br>of <span>prevention.</span></h1><p>HUMAN HEALTH IS WRITTEN IN MANY SIGNALS.<br>WE BRING THEM TOGETHER.</p><div class="actions">{link('focus-areas.html','Discover our research','button')}{link('collaborations.html','Work with C3PH')}</div></div><img src="assets/atlas-heart.svg" width="680" height="700" alt="Conceptual point-cloud illustration of a heart" fetchpriority="high"></div><div class="mock-hero-rule"></div></div></section>
    <section class="section mock-perspective"><div class="wrap"><h2>One person.<br><span>Many dimensions of health.</span></h2><div class="intro-columns"><p>We connect clinicians, scientists, and engineers around a shared question: what can the data we already collect reveal about the disease we hope to prevent?</p><p>Bringing together imaging, ECGs, clinical history, and environmental insights to connect perspectives and create a more complete picture of cardiovascular health.</p></div></div></section>
    <section class="section soft"><div class="wrap mock-directors"><div><span class="eyebrow">Meet our directors</span><h2>Different disciplines.<br>Shared curiosity.</h2><p>Our team brings together clinical medicine, computational science, engineering, and population health.</p>{link('team.html','Meet the full team')}</div>{people}</div></section>
    <section class="section mock-programs"><div class="wrap translation"><div><span class="eyebrow">Our research programs</span><h2>Connecting biology, signals, place, and outcomes.</h2><p>Our interconnected programs bring computational methods to questions in cardiovascular, cardiometabolic, and aging-related health.</p></div><div>{programs}</div></div></section>
    {section('C3PH in the news','Featured publications',featured(data))}
    <section class="section social-updates" id="social-updates" aria-labelledby="social-updates-title"><div class="wrap social-updates-grid"><div class="social-updates-copy"><span class="eyebrow">Connect with C3PH</span><h2 id="social-updates-title">Follow the conversation.</h2><p>Research highlights, team news, and new perspectives on cardiovascular health from C3PH.</p><a class="button" href="https://x.com/C3PH_HM" target="_blank" rel="noopener noreferrer">Follow @C3PH_HM on X</a></div><div class="social-feed"><div class="social-feed-header"><span>C3PH on X</span><a href="https://x.com/C3PH_HM" target="_blank" rel="noopener noreferrer">@C3PH_HM</a></div><div class="social-feed-host" id="c3ph-x-feed"><a class="twitter-timeline" data-height="520" data-theme="light" data-dnt="true" data-chrome="noheader nofooter noborders" href="https://twitter.com/C3PH_HM" target="_blank" rel="noopener noreferrer">Posts by @C3PH_HM</a></div><p class="social-feed-note"><span id="social-feed-status" role="status">Posts load from X when this section comes into view.</span> <a href="https://x.com/C3PH_HM" target="_blank" rel="noopener noreferrer">View latest posts on X</a></p></div></div></section>{cta()}'''

def adapt_body(path,body,data,link):
    headers={
      'team.html':('Team',[('#our-team','Our team')]),
      'focus-areas.html':('Research',[('#programs','Programs'),('#portfolio','Project portfolio'),('#diseases','Disease areas')]),
      'resources.html':('Resources',[('#ecosystem','Data ecosystem'),('#platform','Computational platform'),('#translation','Patents &amp; translation')]),
      'news.html':('News',[('#highlights','In the news'),('#publications','Publications')]),
      'collaborations.html':('Collaborate',[('#collaboration','Start a collaboration'),('#training','Students, fellows &amp; postdocs'),('#institutions','Affiliated institutions')])}
    if path=='focus-areas.html':
        cards=''.join(f'<article class="mock-program" id="{pid}"><span class="program-number">0{i+1}</span><h3>{e(title)}</h3><p>{e(desc)}</p><ul>'+''.join(f'<li>{e(b)}</li>' for b in bullets)+'</ul></article>' for i,(pid,title,desc,bullets) in enumerate(data['programs']))
        portfolio='<div class="mock-portfolio"><img src="assets/atlas-heart.svg" width="680" height="700" alt="Conceptual cardiac point cloud" loading="lazy"><div>'+''.join(f'<article><h3><a href="project-{p["id"]}.html">{e(p["title"])}</a></h3><p>{e(p["summary"])}</p></article>' for p in data['projects'])+'</div></div>'
        diseases=re.search(r'<section class="section soft">.*?</section>',body,re.S).group(0).replace('class="section soft"','class="section soft" id="diseases"')
        body=section('Research programs','Six lenses.<br>One purpose.','<p>Our interconnected programs bring computational methods to questions in cardiovascular, cardiometabolic, and aging-related health.</p><div class="mock-program-grid">'+cards+'</div>','soft','programs')+section('Project portfolio','Clinical questions. Computational answers.','<p>Explore selected published studies and collaborative research involving C3PH investigators. Each spotlight links to its source publication.</p>'+portfolio,id='portfolio')+diseases
    elif path=='news.html':
        body=section('In the news','Research highlights',featured(data),id='highlights')+section('Publications','Published research','<p>Explore selected work by C3PH investigators across imaging, AI, environmental health, prevention, and outcomes research.</p>'+publication_rows(data)+'<div class="actions">'+link('publications.html','Search all publications','button')+'</div>','soft','publications')
    elif path=='resources.html':
        body=re.sub(r'^<section class="page-hero">.*?</section>','',body,flags=re.S)
        body=re.sub(r'^<section class="section">.*?</section>','',body,flags=re.S)
        body=re.sub(r'<section class="section contact-editorial">.*','',body,flags=re.S)
        patents=''.join(f'<article class="mock-publication"><h3>{e(p["title"])}</h3><p>{e(p["record"]["id"]+" · "+p["record"]["type"]+" · "+p["record"]["date"])}</p><p>{e(p["summary"])}</p>{link(p["record"]["url"],"View public patent record")}</article>' for p in data['patents'])
        body+=section('Patents &amp; translation','Turning computational ideas into technologies.','<p>Selected intellectual property and translational technology areas involving C3PH investigators and academic collaborators.</p>'+patents,id='translation')
    elif path=='team.html':
        body=body.replace('<section class="section">','<section class="section" id="our-team">',1)
        body=re.sub(r'<section class="section contact-editorial">.*','',body,flags=re.S)
    elif path=='collaborations.html':
        body=re.sub(r'<section class="section"><div class="wrap"><div class="section-head">.*?</section>','',body,count=1,flags=re.S)
        body=body.replace('<section class="section soft">','<section class="section" id="collaboration">',1)
        body=body.replace('<section class="section soft">','<section class="section" id="institutions">',1)
    if path in headers:
        title,links=headers[path]
        body=body.replace('<h1>','<h2 class="mock-page-title">').replace('</h1>','</h2>')
        return masthead(title,links)+body
    return body
