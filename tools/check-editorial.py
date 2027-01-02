#!/usr/bin/env python3
"""Check local links, metadata, preservation, and research coverage."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, unquote
import json,re,subprocess,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
BASE="d3e1bf2"  # Published baseline before the authorized trilogy release.
ARXIV_CATALOGUE_UPDATES={"cobordism-maps-atiyah-floer", "calabi-yau-smoothability-paper4", "calabi-yau-smoothability-paper5"}
AUTHORIZED_CATALOGUE_UPDATES={"cobordism-maps-atiyah-floer", "cobordism-maps-atiyah-floer-ii", "toric-local-stability-chambers", "small-dolbeault-stability-walls", "toric-blowups-bundles"} | ARXIV_CATALOGUE_UPDATES
# The 27 October abstract review authorizes prose changes for these two entries
# and a new manuscript/archive version only for the spectral companion.
REVISED_METADATA={"toric-tangent-blowups-bundles": {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"},
 "toric-blowups-bundles": set(), # Catalogue anchor differs from manuscript slug.
 "nonsimplicial-toric-stability-chambers": {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"},
 "small-dolbeault-stability-walls": {
 "abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "citation_doi"
}, "cy-vanishing-cycle": {"archive", "archive_history", "citation_doi", "abstract_source", "verified_on"},
 "cy-mixed-smoothing": {"archive", "archive_history", "citation_doi", "abstract_source", "verified_on"}}
# Authorized 2 November bibliography revision of the conifold-relations paper.
# Authorized 3 November Paper 11 revision; its catalogue entry postdates BASE.
REVISED_METADATA["mass-increase-acyclic-cancellation"] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
AUTHORIZED_CATALOGUE_UPDATES.add("calabi-yau-smoothability-paper6")
REVISED_METADATA["cy-conifold-relations"] = {"abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
REVISED_METADATA["calabi-yau-smoothability-paper6"] = set()
# Authorized 2 November revision of paper 10; its catalogue entry postdates BASE.
REVISED_METADATA["singular-hym-metric-growth"] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
# Authorized 30 October series introductions, DOI references and manuscript revision.
for _slug in ("af-cobordism-i", "af-cobordism-ii", "af-cobordism-iii"):
 REVISED_METADATA[_slug] = {"abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi", "resources"}
# The registered arXiv DOIs of the original arXiv papers become their citations (8 December 2026).
for _slug in ("traceless-characters-instanton-gradings", "pretzel-instanton-pillowcase", "toric-tangent-stability", "cy-non-smoothable", "cy-toric-pairs", "cy-mirror-pairs", "exotic-four-manifolds"):
 REVISED_METADATA.setdefault(_slug, set()).add("citation_doi")
for _anchor in ("cobordism-maps-atiyah-floer", "cobordism-maps-atiyah-floer-ii"):
 REVISED_METADATA[_anchor] = set()
# Authorized 7 November compact K3 proof-clarification revisions.
for _slug in ("exceptional-cycles", "integral-reconstruction"):
 REVISED_METADATA[_slug] = {"abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
# Authorized Paper 21 substantive revision; its catalogue entry postdates BASE.
REVISED_METADATA["heterotic-k3-enhancement"] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
# Authorized Paper 22 proof and exposition revision; entry postdates BASE.
REVISED_METADATA["cy-conifold-hodge-spectrum"] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
# Paper 4 now records its original release day and its bibliography revision.
AUTHORIZED_CATALOGUE_UPDATES.add("compact-higgs-finite-planck")
REVISED_METADATA["compact-higgs-finite-planck"] = {"abstract_source", "pdf", "publication_date", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
AUTHORIZED_CATALOGUE_UPDATES.add("compact-higgs-global-constraints")
REVISED_METADATA["compact-higgs-global-constraints"] = {"citation_doi", "abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history"}
# The December revisions retain the original dates and the three Zenodo series.
for _slug in ("fjrw-central-charge-threshold", "fjrw-slope-ordered-factorization", "fjrw-annular-scattering"):
 AUTHORIZED_CATALOGUE_UPDATES.add(_slug)
 REVISED_METADATA[_slug] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive", "archive_history", "citation_doi"}
# Paper III retains its page, catalogue anchor and DOI series under its expanded title.
REVISED_METADATA["fjrw-annular-scattering"].update({"title", "catalogue_title", "status_note"})
# Paper I now specifies primary wall-crossing. The citation DOI is unchanged.
REVISED_METADATA["fjrw-central-charge-threshold"].update({"title", "catalogue_title"})
class Page(HTMLParser):
 def __init__(self,text):
  super().__init__();self.links=[];self.ids=[];self.h1=0;self.feed(text)
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if "id" in a:self.ids.append(a["id"])
  if tag=="h1":self.h1+=1
  for attr in ("href","src"):
   if attr in a:self.links.append(a[attr])
pages=[p for p in ROOT.rglob("*.html") if p.relative_to(ROOT).parts[0] not in {"tools","templates","content"} and p.name!="standalone.html"]
errors=[]
# Update descriptions are mini abstracts; their titles, dates and links identify
# the publication. Reject the recurring page-count and manuscript-framing errors.
update_framing = re.compile(
 r"\b\d+\s*[-–—]?\s*pages?\b|"
 r"\b(?:this|the)\s+(?:paper|preprint|manuscript)\b|"
 r"\b(?:a\s+)?(?:new|revised)\s+(?:paper|preprint|manuscript)\b", re.I)
for update in json.loads((ROOT/"data/updates.json").read_text()):
 match=update_framing.search(update["description"])
 if match:
  errors.append("data/updates.json: "+update["title"]+
                ": write a mini abstract without page counts or manuscript framing: "+repr(match.group()))
for path in pages:
 page=Page(path.read_text());rel=str(path.relative_to(ROOT))
 if page.h1!=1 and rel not in {"portrait/index.html","google5536594b14b40920.html"}:errors.append(rel+": expected one h1, found "+str(page.h1))
 if len(page.ids)!=len(set(page.ids)):errors.append(rel+": duplicate IDs")
 for url in page.links:
  parts=urlsplit(url)
  if parts.scheme or parts.netloc:continue
  target=(ROOT/parts.path.lstrip("/") if parts.path.startswith("/") else path.parent/parts.path) if parts.path else path
  target=Path(unquote(str(target)))
  if target.is_dir():target/= "index.html"
  if not target.exists():errors.append(rel+": missing "+url)
  if parts.fragment and target.is_file() and target.suffix==".html":
   if unquote(parts.fragment) not in Page(target.read_text()).ids:errors.append(rel+": missing fragment "+url)
# 2 January 2027. Page curve revisions retain their original SSRN records.
for _i, _slug in enumerate(("page-curve-transition", "page-curve-higher-dimensions", "page-curve-not-enough"), 1):
 AUTHORIZED_CATALOGUE_UPDATES.add(f"page-curve-paper{_i}")
 REVISED_METADATA[_slug] = {"abstract_html", "abstract_source", "pdf", "revision_date", "verified_on", "archive_is_earlier_version"}
# Preserve existing catalogue entries and manuscript metadata as new papers are added.
before=subprocess.check_output(["git","show",BASE+":papers/index.html"],cwd=ROOT,text=True)
after=(ROOT/"papers/index.html").read_text()
entry=re.compile(r'<li id="[^"]+">\s*<span class="entry-title">.*?</li>',re.S)
old_entries={re.search(r'<li id="([^"]+)"',e)[1]:e for e in entry.findall(before)}
new_entries={re.search(r'<li id="([^"]+)"',e)[1]:e for e in entry.findall(after)}
papers=json.loads((ROOT/"data/papers.json").read_text())["papers"]
by_slug={p["slug"]:p for p in papers}
by_anchor={p["catalogue_anchor"]:p for p in papers}
for anchor, paper in by_anchor.items():
 archive=paper.get("archive") or {}
 if archive.get("name") != "Zenodo":continue
 concept=archive["doi"].rsplit(".",1)[1]
 edition=archive["version_doi"].rsplit(".",1)[1]
 link=f'<a href="{archive["url"]}">Zenodo:{concept}</a>'
 assert new_entries[anchor].count(link)==1,"Missing concept DOI in catalogue: "+anchor
 if anchor in old_entries:
  old_link=f'<a href="https://zenodo.org/records/{edition}">Zenodo:{edition}</a>'
  old_entries[anchor]=old_entries[anchor].replace(old_link,link)
assert all(new_entries.get(k)==v for k,v in old_entries.items() if k not in AUTHORIZED_CATALOGUE_UPDATES),"Unrelated paper catalogue entries changed"
for key in AUTHORIZED_CATALOGUE_UPDATES:
 old=old_entries[key];new=new_entries[key]
 if key=="fjrw-central-charge-threshold":
  prior="The central-charge threshold for wall-crossing in two-variable open FJRW theory"
  revised=prior.replace("for wall-crossing","for primary wall-crossing")
  assert by_anchor[key]["title"]==by_anchor[key]["catalogue_title"]==revised
  assert by_anchor[key]["citation_doi"]=="10.5281/zenodo.23643210"
  old=old.replace(">"+prior+"</a>",">"+revised+"</a>",1)
 if key=="fjrw-annular-scattering":
  prior="Annular scattering in quartic open FJRW theory"
  revised="Relative periods and annular scattering in quartic open FJRW theory"
  assert by_anchor[key]["title"]==by_anchor[key]["catalogue_title"]==revised
  assert by_anchor[key]["citation_doi"]=="10.5281/zenodo.23643218"
  old=old.replace(">"+prior+"</a>",">"+revised+"</a>",1)
 assert re.search(r'<span class="entry-title">.*?</span>',old,re.S)[0]==re.search(r'<span class="entry-title">.*?</span>',new,re.S)[0],"Existing title changed"
 old_links=set(re.findall(r'href="([^"]+)"',old));new_links=set(re.findall(r'href="([^"]+)"',new))
 if key in ARXIV_CATALOGUE_UPDATES:
  old_links={u for u in old_links if not u.startswith("https://zenodo.org/records/")}
  assert len(re.findall(r'href="https://arxiv\.org/abs/\d{4}\.\d{4,5}(?:v\d+)?"',new))==1,"Expected one primary arXiv link"
  assert not any("zenodo.org/" in url or "/10.5281/zenodo." in url for url in new_links),"arXiv must replace the visible Zenodo link"
 if key in REVISED_METADATA and key not in ARXIV_CATALOGUE_UPDATES:
  old_links={u for u in old_links if not u.startswith("https://zenodo.org/records/")}
  assert by_anchor[key]["archive"]["name"]=="Zenodo","Expected one current Zenodo archive link"
 assert old_links <= new_links,"Existing paper resource removed"
old_papers=json.loads(subprocess.check_output(["git","show",BASE+":data/papers.json"],cwd=ROOT))["papers"]
for p in old_papers:
 current=by_slug[p["slug"]]
 allowed=REVISED_METADATA.get(p["slug"],set()) | {"related"}
 if p["slug"]=="exotic-four-manifolds":
  # arXiv:2608.17267v1 gives the original date. The baseline dated the working PDF.
  p["revision_date"]=p["publication_date"]
  p["publication_date"]="2026-08-18"
  allowed.add("verified_on")
 if (p["archive"] or {}).get("name")=="Zenodo" and current["archive"].get("version_doi")==p["archive"]["doi"]:
  # Compare edition provenance and all other baseline fields through the citation migration.
  assert p["archive"]["url"]=="https://zenodo.org/records/"+p["archive"]["doi"].rsplit(".",1)[1]
  p["archive"].update(doi=current["archive"]["doi"],url=current["archive"]["url"],version_doi=current["archive"]["version_doi"])
  p["citation_doi"]=current["archive"]["doi"]
 assert {k:v for k,v in p.items() if k not in allowed}=={k:v for k,v in current.items() if k not in allowed},"Existing manuscript metadata changed: "+p["slug"]
 for r in p["related"]:
  if r["url"]=="https://bwuebben.github.io/papers/fjrw-central-charge-threshold/":
   r["label"]=r["label"].replace("threshold for wall-crossing", "threshold for primary wall-crossing")
 assert all(r in current["related"] for r in p["related"]),"Existing related links removed: "+p["slug"]
assert set(new_entries)=={p["catalogue_anchor"] for p in papers},"Catalogue and manifest differ"
# The six subject guides at research/<guide>/ cover the catalogue exactly once.
guide_links=[]
for guide in (ROOT/"research").glob("*/index.html"):
 guide_links+=re.findall(r'<h3><a href="/papers/([^/]+)/">',guide.read_text())
assert len(guide_links)==len(papers) and set(guide_links)=={p["slug"] for p in papers},"Research guides must cover every paper exactly once"
# Check return routes in the article itself, excluding the shared navigation menu.
article_links={}
for slug in by_slug:
 article=(ROOT/"papers"/slug/"index.html").read_text().split("<article>",1)[1].split("</article>",1)[0]
 base=f"https://bwuebben.github.io/papers/{slug}/"
 article_links[slug]=[urlsplit(urljoin(base,href)) for href in Page(article).links]
for guide in (ROOT/"research").glob("*/*/index.html"):
 route="/"+guide.parent.relative_to(ROOT).as_posix()+"/"
 for slug in re.findall(r'<h3><a href="/papers/([^/]+)/">',guide.read_text()):
  assert any(u.netloc=="bwuebben.github.io" and u.path==route for u in article_links[slug]),f"{slug}: no return link to {route}"
atlas_path="/research/geometry/quantitative-moduli/atlas/"
for item in json.loads((ROOT/"data/stability-degeneration-atlas.json").read_text())["papers"]:
 links=article_links[item["slug"]]
 cards=[u.fragment for u in links if u.netloc=="bwuebben.github.io" and u.path==atlas_path]
 assert cards==[f'paper-guide-{item["id"]:02}'],f'{item["slug"]}: expected one link to its atlas entry'
# Outside the catalogue and the paper pages, a manuscript link leads to arXiv or SSRN when the paper is
# archived there and otherwise to its paper page; a "Read the paper" button follows the same rule and never
# points at a repository PDF. The paper pages and the catalogue keep "current version (PDF)" links.
pdf_urls={r["url"] for p in papers for r in p["resources"] if "PDF" in r["label"]}
archived={p["slug"]:p["archive"]["url"] for p in papers if (p.get("archive") or {}).get("name") in ("arXiv","SSRN")}
READERS=("../","/","#","https://bwuebben.github.io/","https://arxiv.org/","https://papers.ssrn.com/","https://ssrn.com/")
for path in [p for p in ROOT.rglob("*.html") if p.relative_to(ROOT).parts[0] not in {"tools","templates","content","papers","review"}]+sorted(ROOT.glob("*/app.js")):
 text=path.read_text();name=str(path.relative_to(ROOT))
 for url in pdf_urls:
  if 'href="'+url+'"' in text:errors.append(name+": repository PDF link; link the paper page, arXiv or SSRN: "+url)
 for href,label in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>([^<]*[Rr]ead (?:the )?paper[^<]*)</a>',text):
  if not href.startswith(READERS):errors.append(name+": '"+label.strip()+"' must lead to the paper page, arXiv or SSRN, not "+href)
 if '<div class="reading-list">' in text:
  a=text.index('<div class="reading-list">');block=text[a:text.index('</section>',a)]
  for slug,url in archived.items():
   if 'papers/'+slug+'/"' in block:errors.append(name+": reading list links the paper page of "+slug+", which is archived at "+url)
# Catalogue lists keep the shared entry styling (an unstyled list shows bullets).
catalogue=(ROOT/"papers/index.html").read_text()
assert not re.search(r'<ul(?![^>]*class="entries")[^>]*>',catalogue[catalogue.index("<main"):]),"Catalogue lists must use class=\"entries\""
# Absolute links to this site in pages and data must resolve locally, including anchors.
for path in pages+[ROOT/"data/papers.json",ROOT/"data/updates.json"]:
 text=re.sub(r'<script type="application/ld\+json">.*?</script>','',path.read_text(),flags=re.S)
 for url in re.findall(r'https://bwuebben\.github\.io(/[^"\'\s<>)]*)',text):
  parts=urlsplit(url);target=ROOT/unquote(parts.path).lstrip("/")
  if target.is_dir() or not parts.path.lstrip("/"):target/="index.html"
  if not target.exists():errors.append(str(path.relative_to(ROOT))+": missing https://bwuebben.github.io"+url)
  elif parts.fragment and target.suffix==".html" and unquote(parts.fragment) not in Page(target.read_text()).ids:errors.append(str(path.relative_to(ROOT))+": missing fragment https://bwuebben.github.io"+url)
ET.fromstring((ROOT/"feed.xml").read_text())
tree=ET.fromstring((ROOT/"sitemap.xml").read_text())
locations=[n[0].text for n in tree]
assert len(locations)==len(set(locations)),"Duplicate sitemap URLs"
assert not any("/review/" in x or "/tools/" in x for x in locations),"Review tools must not enter the sitemap"
if errors:
 print("\n".join(errors));raise SystemExit(1)
print(f"{len(pages)} pages checked; links and IDs resolve; {len(old_papers)} baseline entries checked with scoped authorized exceptions; six guides cover all {len(papers)} papers; RSS and sitemap parse.")
