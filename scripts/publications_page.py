"""Render the imported PubMed bibliography and an accessible annual chart."""
from collections import Counter
from datetime import date
from html import escape as e

def render_publications(data, link):
    papers=data['publications']
    through_label=date.fromisoformat(data['through']).strftime('%B %d, %Y').replace(' 0',' ')
    years=list(range(2023,int(data['through'][:4])+1))
    totals=Counter(p['year'] for p in papers)
    peak=max(totals.values(),default=1)
    groups=[]
    table=[]
    for y in years:
        value=totals[y]
        bar=f'<button class="publication-bar team" style="--bar-height:{value/peak*100:.2f}%" type="button" data-chart-year="{y}" aria-label="Show team publications in {y}: {value}"><span class="bar-count">{value}</span></button>'
        groups.append(f'<div class="publication-year-group"><div class="publication-bars">{bar}</div><span class="publication-year-label">{y}</span></div>')
        table.append(f'<tr><th scope="row">{y}</th><td>{value}</td></tr>')
    chart=f'''<section class="section publication-timeline" aria-labelledby="timeline-title"><div class="wrap"><span class="eyebrow">Publication timeline</span><h2 id="timeline-title">Research, year by year.</h2><p>PubMed-indexed publications since 2023. Select a bar to explore the team’s publications for that year.</p><div class="publication-chart" role="group" aria-label="Annual team publication counts">{"".join(groups)}</div><p class="provenance">Each PubMed record is counted once, including papers coauthored by team members. {years[-1]} is year to date, through {through_label}. Counts include all PubMed publication types, including reviews, letters, and corrections.</p><details class="publication-chart-data"><summary>View chart data</summary><div class="table-scroll"><table class="data-table"><caption>Annual PubMed publication counts</caption><thead><tr><th scope="col">Year</th><th scope="col">Team publications</th></tr></thead><tbody>{"".join(table)}</tbody></table></div></details></div></section>'''
    filters=f'''<form class="filters publication-filter-form" id="publication-filters" role="search" aria-label="Filter PubMed publications"><div class="field"><label for="publication-search">Search title, author, or journal</label><input type="search" id="publication-search" placeholder="Search publications" autocomplete="off"></div><div class="field"><label for="publication-year">Year</label><select id="publication-year"><option value="">All years</option>{''.join(f'<option value="{y}">{y}</option>' for y in reversed(years))}</select></div><button class="filter-reset" type="reset">Clear filters</button></form>'''
    cards=[]
    for p in papers:
        authors=p['authors'].split(', ')
        full=e(p['authors'])
        author_markup=full if len(authors)<=12 else e(', '.join(authors[:8]))+f', et al. <details class="publication-authors"><summary>All {len(authors)} authors</summary><p>{full}</p></details>'
        cards.append(f'''<article class="pub-card" data-year="{p['year']}" data-search="{e(p['title']+' '+p['authors']+' '+p['journal'],quote=True)}"><h2><a href="{p['url']}" target="_blank" rel="noopener noreferrer">{e(p['title'])}</a></h2><div class="authors">{author_markup}</div><p class="journal">{e(p['journal'])} · <time datetime="{p['date']}">{p['date']}</time></p><div class="publication-record-links">{link(p['url'],'Read on PubMed')}<span>PMID: {p['pmid']}</span></div></article>''')
    return f'''<section class="page-hero"><div class="wrap"><span class="eyebrow">Publications / 2023–{years[-1]}</span><h1>Evidence behind<br>the discovery.</h1><p class="lead">Team publications across institutions, from January 2023 through {through_label}.</p><div class="publication-summary"><strong>{len(papers)}</strong><span>unique team publications</span></div></div></section>{chart}<section class="section" id="bibliography"><div class="wrap"><h2 class="bibliography-title">Explore the publications.</h2><noscript><p>All records are shown below. Enable JavaScript to search, filter, and use pagination.</p></noscript>{filters}<p id="publication-count" class="result-count" role="status" aria-live="polite" aria-atomic="true">{len(papers)} publications</p><div class="pub-list">{"".join(cards)}</div><p class="empty-state" id="publication-empty" hidden>No publications match these filters. Try a broader term or clear the filters.</p><nav class="publication-pagination" aria-label="Publication result pages" hidden><button type="button" id="publication-prev">Previous</button><span id="publication-page"></span><button type="button" id="publication-next">Next</button></nav><div class="publication-provenance"><h3>About this bibliography</h3><p>Retrieved from PubMed on {through_label}. Records are deduplicated by PMID and assigned to the earliest journal or electronic publication date supplied by PubMed. This snapshot covers publications by Sadeer Al-Kindi and Khurram Nasir as one team. Author names are checked against the full author list; affiliation checks resolve selected spelling variants. Records with other full names are excluded. One ambiguous spelling match remains excluded pending review. This is an indexed bibliography, not a complete record of every publication, and does not imply that each paper originated at C3PH.</p><p>PubMed can add or revise citations after this snapshot.</p></div></div></section>'''
