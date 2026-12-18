"""Low-cost public research adapters. Respect source terms and rate limits."""
import requests,xml.etree.ElementTree as ET
UA={"User-Agent":"LUQEN-Research/0.1 (personal research tool)"}
def hackernews_search(query,limit=10):
    r=requests.get("https://hn.algolia.com/api/v1/search",params={"query":query,"tags":"story","hitsPerPage":max(1,min(20,limit))},headers=UA,timeout=15); r.raise_for_status()
    return [{"title":x.get("title"),"url":x.get("url") or ("https://news.ycombinator.com/item?id="+str(x.get("objectID"))),"points":x.get("points"),"created_at":x.get("created_at")} for x in r.json().get("hits",[])]
def arxiv_search(query,limit=10):
    r=requests.get("https://export.arxiv.org/api/query",params={"search_query":"all:"+query,"start":0,"max_results":max(1,min(20,limit))},headers=UA,timeout=20); r.raise_for_status()
    root=ET.fromstring(r.text); ns={"a":"http://www.w3.org/2005/Atom"}
    out=[]
    for e in root.findall("a:entry",ns):
        out.append({"title":" ".join((e.findtext("a:title",default="",namespaces=ns)).split()),"url":e.findtext("a:id",default="",namespaces=ns),"published":e.findtext("a:published",default="",namespaces=ns)})
    return out
