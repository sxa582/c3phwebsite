"""Refresh the two-director bibliography with NCBI E-utilities (no API key needed).

Run: python -X utf8 scripts/import_pubmed.py --through YYYY-MM-DD
The checked-in snapshot is used by build.py; no requests run in visitors' browsers.
"""
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PEOPLE = {
    'al-kindi': ('Sadeer Al-Kindi', '("Al-Kindi S"[Author] OR "Al Kindi S"[Author] OR "Alkindi S"[Author])'),
    'nasir': ('Khurram Nasir', '"Nasir K"[Author]'),
}

def request(endpoint, **params):
    url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/' + endpoint + '.fcgi?' + urllib.parse.urlencode({'db':'pubmed','tool':'c3ph_bibliography',**params})
    for attempt in range(5):
        try:
            time.sleep(.4)
            with urllib.request.urlopen(url, timeout=90) as response:
                return response.read()
        except Exception:
            if attempt == 4: raise
            time.sleep(2 ** attempt)

def text(node):
    return ''.join(node.itertext()).strip() if node is not None else ''

def author_match(author, key):
    last = re.sub('[^a-z]', '', text(author.find('LastName')).lower())
    first = text(author.find('ForeName')).lower()
    initials = text(author.find('Initials')).upper()
    if key == 'al-kindi':
        return last == 'alkindi' and (first.startswith('sadeer') or (not first and initials.startswith('S')) or first in ('s','s m','sm'))
    affiliation = ' '.join(text(n) for n in author.findall('AffiliationInfo/Affiliation')).lower()
    spelling_variant = first in ('khuram', 'kurram') and 'houston methodist' in affiliation
    return last == 'nasir' and (first.startswith('khurram') or (not first and initials.startswith('K')) or first in ('k',) or spelling_variant)

def run(through):
    queries={}; memberships={}; counts={}
    for key,(name,author_query) in PEOPLE.items():
        query=f'{author_query} AND ("2023/01/01"[Date - Publication] : "{through.replace("-","/")}"[Date - Publication])'
        result=json.loads(request('esearch',term=query,retmode='json',retmax=9999))['esearchresult']
        ids=result['idlist']; counts[key]=int(result['count'])
        if len(ids)!=counts[key]: raise ValueError('Search result exceeds retrieval limit')
        memberships[key]=set(ids); queries[key]={'name':name,'query':query,'url':'https://pubmed.ncbi.nlm.nih.gov/?'+urllib.parse.urlencode({'term':query}),'search_count':counts[key]}
        print(name,counts[key],'search results',flush=True)
    ids=sorted(set.union(*memberships.values()),key=int)
    articles=[]; excluded=[]; fetched=set()
    for offset in range(0,len(ids),150):
        batch=ids[offset:offset+150]
        xml=request('efetch',id=','.join(batch),retmode='xml')
        root=ET.fromstring(xml)
        for entry in root.findall('PubmedArticle'):
            pmid=text(entry.find('./MedlineCitation/PMID')); fetched.add(pmid); art=entry.find('./MedlineCitation/Article')
            authors=art.findall('./AuthorList/Author')
            people=[key for key in PEOPLE if pmid in memberships[key] and any(author_match(a,key) for a in authors)]
            if not people:
                excluded.append({'pmid':pmid,'title':text(art.find('ArticleTitle')),'authors':[(text(a.find('LastName')),text(a.find('ForeName'))) for a in authors]}); continue
            journal=art.find('Journal'); issue_date=journal.find('./JournalIssue/PubDate')
            # Prefer the earliest actual journal/electronic publication date so online-first
            # articles are counted once, including when their print issue is next year.
            dates=[]
            for dt in [issue_date]+art.findall('ArticleDate'):
                if dt is None: continue
                year=text(dt.find('Year')) or text(dt.find('MedlineDate'))[:4]
                if not year.isdigit(): continue
                month=text(dt.find('Month')); months={'Jan':1,'Feb':2,'Mar':3,'Apr':4,'May':5,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Oct':10,'Nov':11,'Dec':12}
                month=int(month) if month.isdigit() else months.get(month[:3],1)
                day=text(dt.find('Day')); day=int(day) if day.isdigit() else 1
                dates.append(f'{int(year):04d}-{month:02d}-{day:02d}')
            published=min(dates) if dates else ''
            if not published or not '2023-01-01' <= published <= through:
                excluded.append({'pmid':pmid,'reason':'outside earliest-publication date range','date':published});continue
            names=[text(a.find('LastName'))+' '+text(a.find('Initials')) if a.find('LastName') is not None else text(a.find('CollectiveName')) for a in authors]
            doi=next((text(n) for n in entry.findall('./PubmedData/ArticleIdList/ArticleId') if n.get('IdType')=='doi'),'')
            articles.append({'pmid':pmid,'title':text(art.find('ArticleTitle')),'authors':', '.join(names),'journal':text(journal.find('Title')),'date':published,'year':int(published[:4]),'investigators':people,'doi':doi,'url':f'https://pubmed.ncbi.nlm.nih.gov/{pmid}/','types':[text(n) for n in art.findall('./PublicationTypeList/PublicationType')]})
        print('Fetched',min(offset+150,len(ids)),'/',len(ids),flush=True)
    if fetched != set(ids): raise ValueError('PubMed retrieval is incomplete; previous snapshot preserved')
    if len({a['pmid'] for a in articles})!=len(articles):raise ValueError('Duplicate PMID')
    articles.sort(key=lambda a:(a['date'],int(a['pmid'])),reverse=True)
    result={'updated':through,'start':'2023-01-01','through':through,'queries':queries,'date_basis':'Earliest journal issue or electronic publication date supplied by PubMed; one record per PMID.','publications':articles}
    (ROOT/'content/pubmed.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (ROOT.parent/'pubmed-review.json').write_text(json.dumps(excluded,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Included',len(articles),'unique records; excluded',len(excluded));print('By year',dict(Counter(a['year'] for a in articles)))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--through',default=date.today().isoformat());args=parser.parse_args();run(args.through)
