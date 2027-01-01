# bwuebben.github.io

Source for my personal site, published by GitHub Pages at
**<https://bwuebben.github.io/>**.

Paper releases follow the release protocol kept in the papers repository.

A GitHub *user site* — the repository name must stay exactly
`bwuebben.github.io`, and GitHub allows one per account. Everything is static
HTML, CSS, and client-side JavaScript; there is no
server-side code. The catalogue uses JavaScript for browsing controls, with a
complete static fallback. Apart from the explorers and interactive essays, the pages require no runtime JavaScript (the landing
page carries a JSON-LD `Person` block, which browsers do not execute). The
checked-in pages are ready to serve. A small Python helper updates shared
navigation and stylesheet links when the site's configuration changes.

## Site structure

The top navigation is Home, Research Programs, Explorers, Writing, Papers, Gallery,
Updates, and About. The catalogue has eighteen subject views, title and date
rows, search, sorting, direct manuscript links, and expandable descriptions.
Individual paper pages retain their full abstracts. Its routes include `/research/` and six
subject guides, `/explorers/`, `/gallery/`, `/writing/` and its interactive essays,
`/about/`, `/updates/`, and `/feed.xml`.

The Research Programs menu starts with Overview, followed by the six topic guides
and the focused programme guides, grouped under Topic guides, Focused guides and Atlas. The Atlas subsection links Degeneration to its interactive paper atlas.
The focused guides are Atiyah–Floer theory, Stability & Degeneration, Categorical Kähler Geometry, Open FJRW theory, Calabi–Yau smoothability, Universal curve counting, Theoretical physics, From Curve Counts to Harmonic Forms and Curves, Particles and Symmetry. Equivariant Quantum Geometry has its own section and manuscript group in Geometry & moduli. In `site.json`,
an optional `heading` on a menu link inserts a section label before that link.

Every public HTML page uses the same ∑ browser-tab icon, defined once in
`templates/favicon.html`. `tools/update-site.py` applies it to both shared-layout
pages and standalone explorers; the paper generator uses the same template.
The embedded SVG keeps standalone copies self-contained. The `--check` mode
also detects missing or inconsistent tab icons.

Edit `site.json` for navigation. Editorial page content comes from
`tools/build-editorial.py`; the homepage structure comes from `content/home.html`,
the biography from `content/about.html`, and identity metadata from
`data/person.json`. The essay sources live in
`content/`. Do not edit their generated HTML directly. The complete rebuild ends
with `python3 tools/integrate-site.py` and `python3 tools/update-papers.py`, which
keep the public sitemap and paper pages current. The latter also rebuilds the
compact catalogue through `tools/build-compact-catalogue.py`.

The shared header gets its width, spacing and dropdown layout from
`assets/style.css`. Page-specific styles belong on the content beneath it.
To check header alignment, serve the site locally and run
`node tools/check-site-header.cjs http://127.0.0.1:8000` with Playwright and
Chromium available. Set `BROWSER_CHANNEL=chrome` to use installed Chrome.
The check scans the sitemap and compares each distinct page layout with the
homepage, including the open dropdowns at desktop and phone widths.
The header's column gap tightens at 780px and again at 374px, so the eight
entries stay on one row down to about 685px and on two rows on a 360px phone.
Measure the wrapping again after adding or renaming a top-level entry, and keep
the check's viewport list on both sides of each breakpoint.

The Atiyah–Floer reading route includes Papers I–III: comparison over
𝔽₂, integral transported orientations, and the identification and
normalization of the usual maps. Paper III has its own abstract page,
archived preprint, source and PDF, and appears in the topology guide, the
focused Atiyah–Floer guide and the cobordism explorer’s reading list.

The categorical phase-flow paper in the Stability & Degeneration guide is revised
on 3 November 2026: the 29-page manuscript proves general large-scale cancellation,
separate nonbalanced cohomology relaxation, nonscalar static estimates and sharp
regularity for an explicit family. Its paper page records the original date,
revision date, current public-repository PDF and versioned Zenodo archive.

The heterotic K3 application has its home in the Physics guide, with companion links from Geometry and the focused Stability & Degeneration guide. Its paper page describes the uniform complete leading Yang–Mills amplitude, relative first-order vector correction, selected curvature coefficient and partial next-tree results. The released PDF, Zenodo DOI, full abstract and reciprocal paper links are recorded in `data/papers.json`.

## Rebuilding and checks

Research descriptions in `data/updates.json` are mini abstracts: state the
problem, result and essential qualifications directly. Omit page counts,
"A new preprint", "This paper", "The paper" and publication-availability
announcements. The first sentence must stand alone as the homepage excerpt.
`tools/check-editorial.py` rejects page counts and common manuscript-framing
phrases in update descriptions; it does not replace an editorial read.

Run the whole sequence after any change to editorial sources, essays or paper
data; intermediate states are not consistent, because later steps restore shared
navigation and the sitemap.

```sh
python3 tools/build-editorial.py
python3 tools/build-essays.py
python3 tools/integrate-site.py
python3 tools/update-papers.py
python3 tools/update-site.py --check
python3 tools/update-papers.py --check
python3 tools/check-editorial.py
node tools/check-essay-models.cjs
node tools/check-cobordism-explorer.cjs
node tools/check-at-the-wall.cjs
node tools/check-when-walls-collide.cjs
node tools/check-numerical-count.cjs
node tools/check-scale-explorers.cjs
for f in tools/essay-checks/*.cjs; do node "$f"; done
for f in assets/essays/*.js; do node --check "$f"; done
node --check assets/essay-experiments.js
node --check assets/geometry-overview-model.js
node --check assets/geometry-overview.js
node --check assets/catalogue-browser.js
node --check assets/navigation.js
node --check assets/analytics.js
node tools/check-stability-atlas.cjs
git diff --check
```

## Site analytics

The public site uses Google Analytics 4 for visitor estimates, page views,
countries and referring sites. The [privacy notice](content/privacy.html)
describes the first-party cookies. Include a link to /privacy/ when adding a
standalone page. The shared script runs only on https://bwuebben.github.io.
Local previews send no Analytics traffic.

Keep enhanced measurement and advertising features off for this stream.
The shared script sends the page path without query or fragment and only the
origin of the referring page. Each configuration sends one page view. Direct
PDF requests do not execute this script.

The five events are `paper_pdf_click`, `github_pdf_click`, `arxiv_click`,
`ssrn_click` and `zenodo_click`. Each reports the catalogue slug as
`paper_id`. They measure clicks, including middle clicks, without waiting
for a file to load. The build matches external destinations against
`data/papers.json`. A local PDF supplies the slug from its own path.
Keep the automatic download and outbound click events off to avoid duplicates.

After changing the public measurement ID in `site.json` or the script, run
`python3 tools/update-site.py` and the usual checks. An empty
`google_analytics_id` omits the script. Keep the privacy notice in sync.
Run `node tools/check-analytics.cjs` with Playwright installed to check the
site with all network requests intercepted. Set `BROWSER_CHANNEL=chrome` to
use an installed copy of Chrome.

## Layout

```
index.html              the landing page
content/home.html       homepage introduction, starting routes and section structure
papers/index.html       research papers, grouped by subject
papers/<slug>/           individual paper pages, PDFs, citations, and provenance
data/papers.json         verified paper metadata and public PDF sources
pillowcase-explorer/    interactive trefoil and pillowcase diagrams
conifold-lab/           interactive conifold transitions laboratory
cobordism-explorer/     interactive Atiyah–Floer cobordism explorer
beyond-hrp-lab/         interactive signal-aware portfolio laboratory
at-the-wall/            stability chambers, small spectra, metric response and flow
when-walls-collide/     exact wall crossing, annular holonomy and period comparison
numerical-count/        the theta divisor, triple classes and spectral covers
gallery/                Geometry beyond sight: three sets of images of Calabi–Yau geometry
not-enough.html         Not Enough, an essay with interactive figures (self-contained:
                         its drum eigenmodes are embedded as data)
poem.html               Gradient of Mind (a poem)
portrait/index.html     the portrait at full size (the About page's portrait links here;
                         deliberately absent from the navigation)
site.json               navigation labels, groups, order, and destinations
templates/navigation.html shared navigation markup
templates/page.html     starting point for additional pages
templates/paper.html    shared individual paper page template
assets/theme.css        shared fonts, colours, and reading width
assets/style.css        shared layout and page styles
assets/home.css         homepage layout and responsive styles
assets/paper.css        individual paper page layout
assets/bernd_full_noir.jpg  full-length portrait shown on the portrait page
assets/bernd_dark1.jpg   masthead headshot at full size (the masthead loads
                         the -384 and -576 renditions through srcset)
assets/social-card.jpg  1200x630 link preview (generated — see below)
tools/                  site helpers and link-preview tools
.nojekyll               serve files as-is, skipping Jekyll processing
```

## Link preview

`assets/social-card.jpg` is what LinkedIn, Slack, and iMessage show when the
site, the papers page, or the poem is shared. It is generated, not hand-edited:
the portrait on its own is 2:3, and unfurlers crop to roughly 1.91:1, which
would slice straight through the face. `tools/social-card.html` composes it
against the dark field instead.

After changing the portrait, the name, or the tagline, re-render it:

```sh
tools/render-card.sh
```

## Local preview and editing

The homepage starts with routes for curious readers, researchers and finance
practitioners, followed by the six-paper Selected papers block, a gallery
feature, short subject guides, a featured explorer and recent updates.
The gallery and explorer share the same responsive feature layout. Run
`python3 tools/build-quintic-mesh.py` to redraw the homepage mesh and the gallery
frontispiece from the same plane curve as the three computed views. Edit the
introductory copy and section structure in
`content/home.html`, its selected papers and subject summaries in
`tools/build-editorial.py`, and its layout in `assets/home.css`. Paper titles come
from the catalogue metadata; recent excerpts come from `data/updates.json`.
Run the complete rebuild above after changes.

The compact Papers catalogue's layout and controls live in
`assets/catalogue-browser.css` and `assets/catalogue-browser.js`. The normal
paper build refreshes its layout and asset versions; `--check` also checks the
catalogue. The eighteen subjects and their reading groups are defined in
`tools/catalogue_subjects.py`. The build checks that every paper belongs to exactly
one subject. The six research guides retain their own reading orders.
The [combined curve-counting view](papers/?subject=curve-counting) covers six
subjects drawn from the Universal curve counting guide in `SUBGUIDES`.
The catalogue keeps the original `#field-curve-counting` link for the combined
view and links each subject to its reading guide and the three conjectures.
For catalogue-only edits, run `python3 tools/build-compact-catalogue.py`.
It reuses every existing
catalogue entry, paper record, manuscript link, and paper anchor. Without
JavaScript the full descriptions and subject anchors remain available.

Search uses the short and full titles, subjects, series and summaries. It also
accepts a DOI, a DOI link, an archive number or an arXiv, SSRN or Zenodo record
URL. The build includes identifiers from `archive` and `archive_history`, so a
reference to an earlier edition finds the same paper. The record's preferred
citation still controls its BibTeX. The abbreviation list in
`assets/catalogue-browser.js` applies to both queries and indexed text.
The compact catalogue also extracts AI, language model, machine learning and
M-theory terms from abstract prose, excluding formulas.

With the preview server running, use `node tools/check-paper-navigation.cjs`
with Playwright and Chromium to test search, titles, identifiers, reading
suggestions and keyboard access to the additional links. Set
`BROWSER_CHANNEL=chrome` for installed Chrome.

The catalogue introduction links to [Selected papers in mathematics](papers/mathematics-ranking/)
and [Selected papers in theoretical physics](papers/physics-ranking/).
The selections, order and explanations live in `data/mathematics-ranking.json`
and `data/physics-ranking.json`. The editorial build takes the titles from the catalogue.

Preview the checked-in pages without installing any dependencies:

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

Visit <http://127.0.0.1:8000/>. Refresh after edits. Stop the server with
Ctrl+C. This serves only on your computer; it does not publish anything.

**Theme:** edit `assets/theme.css` for fonts, light/dark colours, and reading
width. The existing Iowan/Palatino/Georgia stack and the poem's Palatino setting
are kept there. Layout, navigation, responsive rules, and page styles live in
`assets/style.css`.

**Navigation:** edit the links in `site.json` or their outer markup in
`templates/navigation.html`. The top level contains Home, Research Programs, Explorers, Writing, Papers, Gallery, Updates, and About.
Add new explorers to the Explorers group in `site.json` and the visual companions in `tools/build-editorial.py`.
Writing's `children` list contains the writing index, Not Enough, Institutional knowledge, Physical limits, the eight essays from Black holes & markets to Nothing condenses alone, and Gradient of Mind. An item with a `children` list becomes a group, rendered as a native HTML
disclosure: click or tap the label, or focus it and press Enter or Space, to
open or close its submenu. Then run after configuration changes:

```sh
python3 tools/update-site.py
python3 tools/update-site.py --check
```

Run this after stylesheet changes too. It propagates navigation to every page
with the shared markers, sets the active-page link, resolves relative paths,
versions both stylesheets by content hash so browsers fetch changed CSS, and
writes the two `theme-color` metas from the light and dark `--bg` values in
`assets/theme.css`.
The dropdowns share a native disclosure group, so only one menu opens at a time.
`assets/navigation.js` adds dismissal on Escape, outside clicks and focus changes.
It also adds a return link when a guide's contents list scrolls out of view.
Navigation is ordinary HTML and works without JavaScript. The helper updates
only the marked navigation and stylesheet blocks; page content stays editable.

Keep changes local while reviewing. Publishing is a separate, deliberate Git
commit and push of the reviewed files to GitHub Pages.

## Google indexing

Use the Search Console property `https://bwuebben.github.io/`. Under **Indexing →
Pages**, inspect the indexed and not-indexed lists and their last-update dates.
For a particular page, enter its full canonical URL in the top **URL inspection**
bar. The indexed result and **Test live URL** answer different questions: the
latter checks present accessibility, not whether the page is already indexed.
After fixing a problem or publishing a significant update, use **Request indexing**
for that page and verify that Google actually accepts the request.

Under **Indexing → Sitemaps**, submit `sitemap.xml` and check that its status becomes
**Success**, not merely that submission was accepted. The live sitemap is
<https://bwuebben.github.io/sitemap.xml>; `robots.txt` also advertises it. Keep its
canonical page list current when adding or removing public pages. It covers the main site, editorial pages and guides, and all 78 individual paper pages. It excludes standalone explorer copies, templates,
tools, verification files, and external paper URLs. Papers linked on Zenodo, arXiv, SSRN,
and GitHub are outside this Search Console property's scope; the papers catalogue
is one page on this domain.

A valid sitemap and successful live test do not guarantee indexing. Record any
remaining fetch errors or pending requests accurately, and allow time for Google
to crawl and update its reports. See Google's [URL Inspection guide](https://support.google.com/webmasters/answer/12482179)
and [Sitemaps report guide](https://support.google.com/webmasters/answer/7451001).

### Individual paper pages

Each catalogue title opens a stable `/papers/<slug>/` page. The shared template
contains the full author-written abstract, Scholar citation tags, ORCID and
archive links, and a BibTeX download. Mathematical notation is static MathML;
the page, abstract, and navigation require no JavaScript. Most pages
serve a verified public PDF. SSRN-only papers without a public PDF have their complete
registered abstracts and a **Read on SSRN** link while PDF downloads are blocked;
their missing mirrors are tracked in the catalogue data. Do not
advertise a local PDF or emit `citation_pdf_url` when no local PDF exists.

Edit `data/papers.json`, `templates/paper.html`, and `assets/paper.css`, rather
than generated page files. Each `record.json` is a generated copy of the paper's
metadata, including its public source and PDF checksum. Manuscript dates,
revision dates, and archive deposit dates are distinct. Stable slugs and existing
catalogue anchors must survive title changes.

For “Where to go next”, add one or two entries under the source paper's slug
in `data/paper-reading.json`. Each entry gives a destination slug in `paper`
and a short explanation of the connection in `reason`. The builder takes the
destination title from the manifest. It keeps the remaining `related` links
under “More related reading” and avoids repeating the main guide link.

```sh
python3 tools/update-papers.py
python3 tools/update-papers.py --check
```

The generator updates pages, citations, provenance, catalogue title links,
sitemap entries, shared navigation, and stylesheet versions. It checks PDF
checksums before writing. `--fetch-pdfs` retrieves a **missing** PDF from its
reviewed public URL and accepts it only if its checksum matches the catalogue;
it does not silently update a manuscript to a new version. The generator uses
only the Python standard library.

For a paper revision, download the latest released public PDF, verify it, and
update the local PDF and its catalogue record together: full abstract, title,
authors, dates, source commit, checksum, page count, and archive identity. Keep
`current version (PDF)` linked to the public repository. Archive links remain
visible even when that archive contains an older revision. Use the preferred public
arXiv, SSRN or other publication record when applicable. For a Zenodo-primary
paper, verify the parent DOI on the published record. Store this concept DOI in
`archive.doi` and `citation_doi`, its resolver link in `archive.url`, and the
released edition DOI in `archive.version_doi`. The catalogue, paper page,
BibTeX and indexing metadata cite the concept DOI across revisions. While
doi.org registration is pending, use Zenodo’s working `/doi/<concept DOI>`
link and set `citation_doi_pending`. Do not rebuild or
change the manuscript as part of a website refresh. Preview representative long
titles, mathematical abstracts, and archive-only pages at desktop and phone
widths. Actual Scholar inclusion remains a separate verification.

## The Pillowcase Explorer

`pillowcase-explorer/index.html` is a guided, interactive trefoil example, linked
from the shared navigation and the instanton-knot papers. Preview it at
<http://127.0.0.1:8000/pillowcase-explorer/>. Its five steps cover cutting the knot,
boundary characters, immersed curves, intersections, and the chain complex.

The page uses the shared site navigation, fonts, and light/dark theme. Its styles
are scoped to `.pillowcase-app`; `site.css` provides theme adjustments. In light mode
the SVG diagrams keep their sage paper palette; in dark mode `site.css` supplies a
dark diagram palette through `--diagram-*` variables, which `app.js` reads with the
light colors as fallbacks. `model.js` contains the
mathematical model and `app.js` handles interaction. No build step or external
runtime dependencies are required. Run `python3 tools/update-site.py` after
editing these assets too: it versions their URLs by content hash.

`standalone.html` preserves the original portable export, without the site's
navigation or theme. The integrated page also needs the parent `assets/` folder.

## The Conifold Explorer

`conifold-lab/index.html`, titled *Calabi–Yau Geometry at the Threshold*, is linked
under Explorers → Conifold Transitions. It uses the shared navigation and site
theme, including fonts, backgrounds, text, and burgundy accents in light and dark
mode. Its canvas and SVG drawings read their colors from the same theme; a muted
ochre distinguishes the exceptional curves. Styles are scoped to `.conifold-app`.
Preview it at <http://127.0.0.1:8000/conifold-lab/> and run
`python3 tools/update-site.py` after editing its assets to refresh their versions.

## The Atiyah–Floer Cobordism Explorer

`cobordism-explorer/index.html`, titled *Four Dimensions, Two Languages*, is linked
under Explorers → Atiyah–Floer Cobordism and from the corresponding Paper I entry. Seven chapters
explore cobordisms, the Atiyah–Floer dictionary, handle maps, a commuting square,
compression-body collapse, composition with orientation signs, and the comparison
of two orientation systems. The last chapter computes, exactly over the integers, a
nine-generator ℤ/4-graded complex, the one-component sign change between the
calibrated and sphere-positive systems, and the normalizer that intertwines them;
`node tools/check-cobordism-explorer.cjs` verifies these finite models.

The page uses the shared navigation without page-specific positioning, and its
explorer header and introductory spacing follow the other explorers. It uses
the shared fonts and warm neutral and burgundy theme in light and dark mode.
`site.css` scopes the design to `.cobordism-app`; the
canvas and SVG diagrams use the same theme, with ochre for the second family
of geometric objects. `standalone.html` uses `style.css` and can be copied
with `app.js` and `math.js` to any static host, or opened locally. There is no build
step and no JavaScript dependency. Google Fonts are optional; local fallbacks work
offline. Run `python3 tools/update-site.py` after editing the integrated assets.

All four integrated explorers end with a “From picture to paper” section:
five knot-instanton papers, six Calabi–Yau smoothability papers, the
cobordism papers, and the Beyond HRP paper with its replication code
respectively. A manuscript without a catalogue page yet is listed with a link
to its research guide instead of a paper page. Titles follow `papers/index.html`.
Manuscript links in explorers' "Read the paper" buttons, reading lists and essays
lead to arXiv or SSRN when the catalogue's archive record names one and otherwise
to the paper page. `tools/integrate-site.py` rewrites repository PDF links accordingly
(absolute site addresses on `standalone.html` copies). `tools/check-editorial.py` fails on
a remaining repository PDF link or a reading-list entry that bypasses an arXiv or
SSRN record. Only the catalogue and paper pages keep "current version (PDF)" links.
The common reading-section layout lives in `assets/style.css`.

The geometry is schematic and the finite-dimensional algebra is an illustrative
model, not a computation of instanton homology. The on-page source guide records
the distinction and the scope of Papers I and II, including the overall sign in
the integral comparison.

## The Beyond HRP Portfolio Lab

`beyond-hrp-lab/index.html`, titled *Give the hierarchy an expected return*, is
linked under Explorers → Beyond HRP and from the paper's entry on the papers page
(`papers/#beyond-hrp`). Four tabs compare HRP, HRP-μ, HRP-Σμ, and CRISP on eight
illustrative assets: live forecasts, the allocation tree, the CRISP sweeps, and a
seeded estimation-noise experiment. Every weight is computed in the browser.

Styles are scoped to `.portfolio-app` in `site.css` and follow the site's fonts and
light/dark theme. The chart colors are theme variables, with CRISP in the burgundy
accent. `standalone.html` keeps the original portable design with `style.css`.
Preview it at <http://127.0.0.1:8000/beyond-hrp-lab/> and run
`python3 tools/update-site.py` after editing its assets. Its own README records the
file layout and the scope of the illustration: it is educational, not a backtest.

## The Gallery

`gallery/index.html`, titled *Geometry beyond sight*, is the Gallery entry in the
top navigation. It uses the shared navigation, fonts and light/dark theme; its
styles are scoped to `.gallery-app` in `gallery/style.css`. The frontispiece
is a transparent SVG with fine lines in the theme's accent colour. The plates
keep a dark ground in both appearances. Preview it at
<http://127.0.0.1:8000/gallery/>.

The page has three sets, and each ends with a provenance note that must stay
accurate: generated artwork that was not computed from an equation, generated
interpretations of the plane quintic that were not verified against it, and
numerical renderings of the affine curve u⁵ + v⁵ = 1. `gallery/metal_quintic.py`
is the source of the three computed views and is offered for download on the
page; it needs NumPy and VTK with offscreen EGL rendering and writes PNG files,
which are converted to WebP for the page. The final section states what the
computed images show: part of a genus-six curve inside the Fermat quintic
threefold, not the threefold or its Ricci-flat metric.

At 980px and wider, the bottom of the frontispiece image aligns with the last
paragraph of the introduction. The caption sits in its own grid row below.
Below 1140px the heading spans both columns, and below 980px the image and
caption sit between the opening paragraph and the remaining text.

To add an image, put a WebP file in `gallery/images/`, add a `figure` with a
`plate` link, the pixel `width` and `height`, descriptive alt text and a caption
to the appropriate set, and place it under the provenance note that describes
it. `app.js` enlarges a plate in a native dialog; without JavaScript the link
opens the image file. Run `python3 tools/update-site.py` after editing
`style.css` or `app.js` to refresh their versions.

### The film

The last section, `#film`, shows the short film *Geometry beyond sight*
(YouTube `dwxV-vijsow`, 2:41). The page loads no YouTube code until a visitor
presses play: `app.js` then replaces the poster (`images/film-poster.webp`, the
film's own thumbnail) with a youtube-nocookie player that loops (`loop=1` with
the video as its own `playlist`, which YouTube requires for looping). The
chapter timeline seeks within the player; each segment's width is its share of
the running time, set by `--from` and `--to` in seconds. Without JavaScript
every play link opens the film on YouTube. The page head carries a
`VideoObject` JSON-LD block for the film.

## The papers page

`papers/index.html` holds the Papers section formerly on the landing page.
Edit paper entries here. Its subject groupings, descriptions, and links are
preserved, with heading levels adjusted for a standalone page. Preview it at
<http://127.0.0.1:8000/papers/>.

The exotic four-manifolds entry presents *Toward an exotic S²×S² and an
exotic ℂP²#ℂP̄²*. Its title links to [arXiv:2608.17267](https://arxiv.org/abs/2608.17267),
and its latest-version PDF link points to `paper/main.pdf` in the
[exotic-s2xs2 repository](https://github.com/bwuebben/exotic-s2xs2).
The description states the complete group presentation and structural
results while leaving the final filling question open. The October 21,
2026 PDF is a 56-page working revision. Its proposed capacity obstruction,
exact-torus transfer-kernel construction, and conditional symplectic-homology
discussion await independent mathematical verification. The group-algebra
criterion does not establish its required nonvanishing or decide the group.
Keep the title linked to arXiv and the latest-version link pointed at the
repository PDF. The repository
contains the self-contained source and two Python standard-library
verification scripts; keep these links and qualifications aligned with
its README.

The toric stability entries share the
[toric-tangent-stability repository](https://github.com/bwuebben/toric-tangent-stability).
Paper 2, *Tangent stability on toric Fano blowups and bundles*, links directly to
its PDF and [separate guide](https://github.com/bwuebben/toric-tangent-stability/tree/main/paper2).
Its summary distinguishes the blowup-tree theorem from the sharp extremum within
the stated bundle class, identifies the computer-assisted proof components, and
leaves the unrestricted Picard bound open. Keep these qualifications when updating
the entry; Paper 2 is a separate preprint, not a replacement for Paper 1.

The Calabi–Yau smoothability and open FJRW papers each have their own
subsection, with one entry per paper linking to its PDF and source directory in
the [six-paper repository](https://github.com/bwuebben/calabi-yau-smoothability)
and the [open FJRW repository](https://github.com/bwuebben/open-fjrw-scattering).
Once a paper is on arXiv, its title links to the arXiv abstract instead and the
note adds the arXiv identifier (Calabi–Yau Paper 1 is arXiv:2609.28499).
The Calabi–Yau subsection note states that database-wide counts use the verified
Kreuzer–Skarke input copy, and Paper 5's entry states its degree and projection
hypotheses. Keep these entries aligned with the repositories' paper guides when
the manuscripts change.

## The poem page

`poem.html` is the HTML setting of the LaTeX source for *Gradient of Mind*; the
epigraph on the landing page links to it.

Its mathematics is **pre-rendered with KaTeX at build time**, not typeset in the
browser. `tools/render-poem-math.js` runs `katex.renderToString` over the four
formulas and writes the markup straight into the page, so the site ships no
runtime JavaScript and depends on no CDN — only `assets/katex/katex.min.css`
and the woff2 fonts beside it (324 KB in total, and the `.woff`/`.ttf` fallback
URLs are stripped from the CSS because they are not shipped).

Each formula is emitted as HTML for sighted readers plus MathML for screen
readers; the KaTeX stylesheet hides the MathML visually. That stylesheet also
prefixes a few generic KaTeX class names (`base`, `strut`, `sizing`, ...) with
`katex-`, and the script renames its output to match. To change a formula,
edit its TeX in `tools/render-poem-math.js` and re-run the script. It writes
the markup straight into the `.pmath` blocks of `poem.html`, matched by their
`data-formula` attributes:

```sh
npm install katex        # once, anywhere on NODE_PATH
node tools/render-poem-math.js
```

KaTeX colours itself from the inherited CSS `color`, so the maths follows light
and dark mode with no extra work.

## Search discovery

The paper titles and full descriptions are ordinary HTML, reachable through
the Papers link on every page. Each page has a canonical URL and descriptive
metadata. `robots.txt` allows crawling and advertises `sitemap.xml`; add new
public pages to the sitemap when adding them. Preserve
`google5536594b14b40920.html`, the existing Google verification file.

The portrait page exists so that Google Images can find the full-length
photograph: Google indexes pictures it finds in `img` elements on crawled
pages, not files that are merely linked. `portrait/index.html` embeds
`assets/bernd_full_noir.jpg` with the name in the title, alt text, and
caption, carries an `ImageObject` block, and is listed in `sitemap.xml`
with an image entry. It is not in `site.json`, so it appears in no
navigation; the portrait on the About page is its one internal link, which
keeps it from being an orphan page. The landing-page portrait links to About. The landing
page's `Person` block lists the same photograph first in its `image` field.

Preserve both name forms: **Bernd Johannes Wuebben** and **Bernd Wuebben**.
The portrait caption and structured metadata preserve both names; the homepage,
portrait, and papers metadata use the same `Person` identifier
(`https://bwuebben.github.io/#person`) with `alternateName: "Bernd Wuebben"`.
Keep image alt text descriptive and keep this identity metadata consistent.
Do not add invisible keywords or text styled to match the background for search
engines. Visible captions and accurate structured data provide the connection.

After publishing, submit `https://bwuebben.github.io/sitemap.xml` in Google
Search Console. Inspect `https://bwuebben.github.io/papers/` and
`https://bwuebben.github.io/portrait/` there and request indexing, then
monitor the Page Indexing report. Crawling and indexing are
Google's decisions; these files make discovery possible but do not guarantee
indexing or rankings.

## Sub-pages

New pages can live in their own directory:

```
writing/index.html   ->  https://bwuebben.github.io/writing/
```

Copy `templates/page.html` to the new location, replace its title, description,
and content, add its link to `site.json`, and run `python3 tools/update-site.py`.
Keep the `site:navigation` and `site:styles` comment markers and the `main` ID.
The helper supplies the same navigation and theme, including correct relative
links at any directory depth. The `tools/` and `templates/` directories are
excluded from propagation.

Separate repositories publish under their own path instead — a repository named
`foo` with Pages enabled serves at `https://bwuebben.github.io/foo/`, independent
of this repository.

## Custom domain

To move the site to a domain of your own, add a `CNAME` file containing the bare
domain, point the DNS records at GitHub, and enable *Enforce HTTPS* in the
repository's Pages settings.

## Calabi–Yau reading guide

The [Calabi–Yau guide](https://bwuebben.github.io/research/calabi-yau/) gives
routes through smoothability, deformation spaces, mirror relations and universal
curve counting. The compact-Higgs papers are optional physics companions. The main physics sequence is 1 → 2 → 4;
Paper 3 is a specialist branch after 2. Its source fragments are
`content/calabi-yau-reading-guide.html` and
`content/calabi-yau-physics-companions.html`, rendered by `tools/build-editorial.py`.
Maintain the reached-component and physical-model qualifications.

The [Universal curve counting guide](research/calabi-yau/universal-curve-counting/)
opens with a seven-part route from multiple covers to the missing normal line
on a quintic. Edit `content/universal-curve-counting-guide.html` for the story,
the question of identity and the short reading path. Keep the detailed arguments
in `content/universal-curve-counting-topics.html`. The four illustrated guides
open in place, so links to individual calculations retain their original URLs.
Link each listed paper in the prose using `/papers/<slug>/`. With
`inline_archives` enabled the editorial build checks coverage across all three
fragments and turns the links into arXiv links or direct Zenodo records for
the catalogued editions. A paper with `guide_use_concept_doi` set to true uses
its verified Zenodo concept link in the guide so the link follows revisions.
The numbered list keeps the local paper pages.
The parent guide keeps the transition examples at `#universal-curve-counting`.

Edit `content/universal-curve-counting-experiment.html` for the three experiments.
The equatorial lifts for the map z ↦ zᵈ are in `assets/universal-curve-counting.js`.
Keep the degree-two universal class comparison distinct from the compact
genus-ten quartic example. The reflection rows come from Ω₃ in genus two with
both auxiliary variables set to one, at the leading q power and two powers
later. Translate the weights by nine for degrees 2 and 0. The first coefficient
alone fixes the only possible centre. `tools/curve_figures.py` generates the
sphere, weights, quartics, torus, order-four graph and four-node lift table.
Test all fifteen margin figures, the experiments and the four topic routes with
`node tools/check-universal-curve-counting.cjs http://127.0.0.1:8000`.
The two-circle introduction belongs to
Physics. The mathematical papers in `CIRCLE_MATH` in `tools/build-editorial.py`
share the `#circle-exchange` reading route, the Physics companion list and the
Circle exchange & topological strings subject. The spectral papers link to
`#spectral-covers`, `#spectral-cubics` and `#transverse-spectral-pairs` in that section.

## Focused guides

Use [From Curve Counts to Harmonic Forms](research/geometry/from-curve-counts-to-harmonic-forms/)
as the starting template for new focused guides. Keep the opening to a question,
a concrete example and a quiet illustration. In each main section put the
question and one small mathematical figure together in the header, with the
explanation in the following div. Start from `content/harmonic-forms-guide.html`
and set `illustrated=True` in `SUBGUIDES`. This loads `assets/illustrated-guide.css`
before the guide's own stylesheet. The header stays alongside its argument
on larger screens and precedes it on a phone. Give each figure a caption,
accessible description and, where it clarifies the argument, a keyboard
control that also works without JavaScript. Check both colour schemes.
Announce a new guide in `data/updates.json` for Updates, the homepage and RSS.

A programme that has outgrown its section of a subject guide gets a focused guide
nested below that guide, such as
[Atiyah–Floer theory](https://bwuebben.github.io/research/topology/atiyah-floer/)
under Knots, four-manifolds & Floer theory. Its sections live in one fragment,
`content/atiyah-floer-guide.html`; `SUBGUIDES` in `tools/build-editorial.py` names
the fragment, the question and intro, and the manuscripts in reading order.
Each group anchor is the default destination from its paper pages. Use
`paper_anchors` for finer destinations within the focused guide.
When adding a focused guide, add its short title and route to the Research Programs
menu's Focused guides section in `site.json`, and run `python3 tools/update-site.py`.
The manuscripts list may name a manuscript in preparation (`FORTHCOMING`), which is
shown with a summary and no link until its catalogue record exists; then the
`FORTHCOMING` entry is removed and the slug stays in the list. The parent guide
keeps every paper in its own manuscripts list, so the six subject guides still cover
the catalogue exactly once; the paper pages of the focused guide's manuscripts link
to the focused guide. Stages belong to programmes, not to guides: on the research
index a programme with a focused guide links to it, and the stage table uses
the same destination while retaining the programme stage. The topology guide
has two programmes,
"Knots and the pillowcase" (`content/topology-knots.html`, developing) and
"Atiyah–Floer functoriality" (`content/topology-atiyah-floer.html`, integrated:
Paper III joins the signed comparison to the usual framed instanton maps).

### From Curve Counts to Harmonic Forms

The [mathematical guide](research/geometry/from-curve-counts-to-harmonic-forms/)
starts with the seven copies in Hitchin cohomology and ends with the open
class comparison for the balanced triple. Edit `content/harmonic-forms-*.html`
and `assets/harmonic-forms.css`. The parent section is
`content/geometry-harmonic-forms.html`. The build draws the three-point
contours with `tools/harmonic_contours.py`. The first four controls work without
JavaScript. In the sixth section, `assets/harmonic-forms.js` reads the seven
dimensions and ranks from the table in the HTML. The interactive groups are
dimensions at determinant power zero. The dial shows candidate lines in the
span of two scalars. No candidate has been identified on the curve. The
weight table and argument remain available without scripting. The guide uses `shared_papers` to give each manuscript a second
reading route while preserving the existing subject catalogue and paper links.
Test the local preview with
`node tools/check-harmonic-forms.cjs http://127.0.0.1:8000`.

### Theoretical physics

The [focused guide](research/theoretical-physics/) introduces four themes.
Each theme groups one or more of the seven subject reading lists. Keep the
subject anchors on their questions in the text so that the paper pages link
directly to the relevant discussion. The [topic guide](research/physics/) keeps
its detailed programme notes. Edit the account and figures in
`content/theoretical-physics.html` and the reading order in `tools/physics_guide.py`.
Each entry also links back from the paper page to the relevant question.
The build checks coverage of the physics selection, the topic guide and its
companion list. Run `node tools/check-theoretical-physics.cjs http://127.0.0.1:8000`
against the local preview to check the routes, the reading lists and all seven
positions of the six-qubit experiment.

### Curves, Particles and Symmetry

The [programme guide](research/curves-particles-and-symmetry/) connects the
Calabi–Yau, Geometry and Physics guides. Each paper keeps its existing catalogue
home. Edit the detector experiment, two-point collision, three conjectures and
five questions about the genus-two double in
`content/curves-particles-and-symmetry.html`
and the homepage feature in `content/home-curve-programme.html`. The Research
overview uses the shorter `content/curve-programme-feature.html`.
The editorial build calls `tools/curve_programme.py` to draw the heat profiles, collision,
Möbius strip, torus and probability horn and to assemble the contents and reading lists.
The determinant chains are inline SVG in the guide source. The figures remain readable
without scripting. Interactive controls are enabled by `assets/curves-particles-and-symmetry.js`.

The experiment uses the paired half-lines in §2 of the fifth survey edition.
Each plot shows the even minus odd heat density summed over the two rays.
Keep the Python illustration at β = 16 and R = 1 in sync with the interactive
starting values. The sliders use β = 2^(t/10) and R = r/20, with a separate
infinite endpoint on each. Integrate analytically and retain the order of the
limits. Time first gives 1 and 0. Range first gives 1 and 1. These are
properties of the half-line models. The wrapped-membrane problem remains open.

The torus exchanges the roles of the exponents of x⁻²y with a shift of two.
The chains show multiplication before and after passing to the associated graded.
The horn displays the rescaled limiting density in the framed model. The opening
illustration is `assets/illustrations/genus-two-curve.svg`. In the two-point
exhibit in section III, the script moves the pair along a line at angle θ. Its mark on the sphere travels
through twice that angle since a half-turn gives the same line. Edit
`READING_PAIRS` for the four questions and eight papers. The derived
`FEATURED` list also supplies the return links on their paper pages.
The separate three-guide table below the homepage feature is in
`content/home.html` with styles in `assets/home.css`. Add each
new research paper to one subject in `PAPER_GROUPS`. The build checks coverage against the three
subject guides and takes paper titles from the catalogue. Keep the expandable
list heading free of a paper count.

The lecture and survey have individual paper records. Keep both PDFs in the
guide directory byte-identical to the current paper copies in `papers/`. Preserve
the guide URLs and check the page counts when replacing them. The featured paper
pages link back to the programme alongside their subject links. With a preview server
running, use `node tools/check-curve-programme.cjs http://127.0.0.1:8000`
to test all the figures and controls, conjectures, grading table, PDFs and reading routes.

## Open FJRW theory

The [focused guide](research/geometry/open-fjrw/) follows the quartic example
through the signed residue correspondence. The overview keeps the existing
[`#fjrw-scattering` anchor](research/geometry/#fjrw-scattering).
Edit `content/open-fjrw-guide.html` for the argument and
`content/open-fjrw-disks.html` for the five gluings. The diagram uses native
radio buttons and `assets/open-fjrw.css`. Its signs refer to the change in the
Hamiltonian coefficient. Paper 5 explains the sign conversion from the
critical cylinder.

`FJRW_GROUPS` in `tools/build-editorial.py` supplies the manuscript sequence
to both guides and the catalogue. Keep the paper links in
`when-walls-collide/index.html` and the reading suggestions in
`data/paper-reading.json` aligned with that sequence. The fixed-ends section gives the winding criterion for two marked points.
A geometric choice of the section throughout a degeneration remains open.

## Stability and Geometric Degeneration

The short name is **Stability & Degeneration**. The focused guide asks how
degeneration can reveal the geometry and topology of moduli spaces; its subtitle
is "From singular limits to nearby geometry". The existing URLs and anchors
remain unchanged; "stability walls" is still used in paper titles and mathematical prose.

The [focused programme guide](https://bwuebben.github.io/research/geometry/quantitative-moduli/)
leads with the route from degeneration data to nearby geometry and compact
global K3 topology and metric limits. It identifies the bundles, slope-stability, polarization walls
and the distinction between bundle metrics and moduli-space metrics. The general
compact-Kähler local theorem and the K3 applications establish local
topology and metric geometry; a dedicated section explains the compactification
and attaching data required for global topological applications. The uniform
asymptotic-phase theorem gives the general local dynamical reduction and C¹ phase
under coefficient confinement and small initial normal displacement; it leads
the dynamical reading route.
The essential cubic bicubic example and singular-flow
obstruction retain their scope. The earlier chamber, spectral, balancing and
quotient-metric papers retain their constructions and additional consequences.
Its source is `content/quantitative-moduli-guide.html`; the opening diagram
in `content/quantitative-moduli-figure.html` connects degeneration data to nearby
geometry, K3 wall crossing and compact global assembly with specified inputs. A wireframe wall-crossing
schematic illustrates the opening, and the mathematical-setting section explicitly
introduces the quantitative dynamical Kobayashi–Hitchin programme. Its signed
two-factor flow plot shows the exact model profile in dimensionless variables,
with the actual-flow comparison and its scope explained alongside it. Regenerate
these two SVG assets with
`uv run --with matplotlib python tools/build-quantitative-moduli-figures.py`.
Both support light and dark appearance; the wall-crossing surfaces are schematic.
The theorem section
retains the full finite equations and three stationary comparisons.
Inline SVG figures show the five K3 walls,
the cubic obstruction, a vanishing graph mode, relative error and the two kinds
of singularity. The cubic diagram is explicitly a real slice of the reduced
zero set and does not depict embedded nonreduced structure.

`SUBGUIDES` in `tools/build-editorial.py` groups the manuscripts by mathematical
role, starting with the general local theorem. References use descriptive titles
and links; manuscript numbers indicate the suggested reading order. Styles are
confined to `assets/quantitative-moduli.css`. Native disclosures carry technical hypotheses;
the fixed locally free background, scope of the stationary theorem and confinement
and initial-displacement hypotheses of the dynamical theorem remain visible in
the main text. The guide preserves every existing anchor and the link to At the Wall.
Six reading routes distinguish the general theorem, K3 geometry, fixed-base dynamics,
curve dynamics, the type-K threefold branch, and spectra with inverse geometry.
The frontier table separates all-time curve tracking without a weakest-rate bound
from type-K tracking with a positive rate bound and fixed-ray Ricci-flat conifold
spectra. Marked inverse results retain their observational and geometric inputs.
Fixed-background dependence, coordinate-sensitive error orders,
K3 rescaling hypotheses and the distinction between cubic obstruction and
spectral scale separation remain explicit. Compact K3 contractions without bubbling now
have global harmonic completion and integral attachment calculations. Reconstruction
without complement and monodromy input, bubbling, general entry and confinement,
the algebraic asymptotics of the corrected finite flow and the singular replacement
law remain separate questions.
Exponential tracking is distinguished from convergence to equilibrium.
The topology sought is primarily that of moduli spaces; implications
for the base manifold require an additional argument.

The [Geometry & moduli overview](https://bwuebben.github.io/research/geometry/#stability-degeneration)
leads with degeneration as a route to geometry and topology, including compact
K3 integral attachments and global harmonic metric collapse. Its introduction,
scope, reading route and homepage summary reflect the same programme as the
focused guide. The global theorem retains absence of an ideal boundary and full
convergent quiver charts with module-simple points; additive reconstruction and
middle-degree attachment calculations retain their different global inputs.
Finite successive metric limits retain normalized-level and basepoint convergence.

The overview has a separate visual reading route in
`content/geometry-reading-guide.html` and an opening contraction schematic in
`content/geometry-overview-hero.html`. Its three programme sections retain the
full mathematical scope and manuscript list. The compact K3 period experiment
comes from `content/geometry-cycle-experiment.html`, included in the stability
section by the editorial builder. `assets/geometry-overview-model.js` supplies
the period formulas; `assets/geometry-overview.js` connects logarithmic controls
and presets to the SVG and area readouts. The common period scale is assumed
sufficiently small, with no numerical radius asserted. Cycle areas are exact;
drawn lengths only illustrate square-root scale estimates. The integral form
and boundary group stay fixed within the chamber, and global reconstruction
requires global complement and restriction data, now explicitly calculated for the marked six-chamber family in the integral-attachment paper. No differential equation is
solved by the interaction. All new styles are in `assets/geometry-overview.css`.
The diagrams and initial period values remain readable without JavaScript.

At the Wall retains its weak-spectrum and response experiments. Its reading
section connects them to the general local, asymptotic-phase and compact K3
results using descriptive paper titles. Its original scalar flow profile is
not presented as a simulation of the general phase theorem. The overview's
compact K3 experiment introduces a different topic for a future companion.

When adding a result, update both guides' introductions, scope and open questions,
as well as their manuscript lists and the homepage programme summary. Keep the
individual paper records and full abstracts as the source for publication data.
Singular quotient metrics belong to the stability programme. Both existing
`#singular-quotient-metrics` anchors remain available in the catalogue and the
Geometry overview; the focused guide uses the same anchor for its moduli section.
The catalogue reading links, research index, individual paper contexts and
At the Wall link to the focused guide. Every manuscript retains its full abstract,
pinned PDF, citation and archive record in `data/papers.json`.

The [harmonic-path paper](https://bwuebben.github.io/papers/harmonic-paths-and-honeycombs/) was published on 4 November 2026. Its 45-page manuscript treats all finite ranks in the specified A₂ setting, with equality uniqueness under first-order matching. The paper page, programme guides, catalogue and Updates link the current public-repository PDF and Zenodo archive; the full abstract, original date and PDF checksum are recorded in `data/papers.json`.

Paper 13, [Metric wall crossing in rank-three K3 bundle moduli](https://bwuebben.github.io/papers/k3-metric-wall-crossing/), was published on 6 November 2026. The 21-page preprint applies the stationary and quotient-metric methods to local K3 moduli geometry. Its full abstract, original date, source, exact public PDF and [Zenodo archive](https://doi.org/10.5281/zenodo.24021821) are recorded in `data/papers.json`.

Paper 14, [Quantitative metric wall crossing for K3 bundle moduli](https://bwuebben.github.io/papers/quiver-metric-wall-crossing/), was published on 6 November 2026. The 30-page preprint proves a general local harmonic/quiver comparison and applies it to a rank-five, two-parameter wall crossing. Its full abstract, original date, source, exact public PDF and archive identity are recorded in `data/papers.json`.

Paper 15, [Quantitative local models for Hermitian–Einstein metrics](https://bwuebben.github.io/papers/local-hym-reduction/), was published on 7 November 2026. Its 22 pages give the general local stationary comparison on compact Kähler manifolds and a stable bundle with essential cubic obstruction. The full abstract, original date, source, exact PDF and archive identity are recorded in `data/papers.json`.

[Uniform asymptotic phase for Hermitian–Yang–Mills flow near a polystable bundle](https://bwuebben.github.io/papers/uniform-hym-phase/) gives exact local dynamical reduction with C¹ initial phase and uniform relative metric tracking under coefficient confinement and small normal displacement. It retains the full obstruction and arbitrary multiplicities. Its original date, full abstract, public source, exact PDF and Zenodo archive are recorded in `data/papers.json`; the programme guide distinguishes this confined result from global entry and confinement questions.

The compact K3 pair, [exceptional cycles](https://bwuebben.github.io/papers/exceptional-cycles/) and [integral reconstruction](https://bwuebben.github.io/papers/integral-reconstruction/), connects primitive cycles and calculated integral attachments to actual harmonic metric degeneration on compact fourfolds and an eightfold. The programme guide now distinguishes these no-bubbling results from reconstruction without complement and monodromy input, cup-product reconstruction and positive-charge compactification. Both records retain their original 7 November 2026 date and a separate revision date, full abstract, exact public PDF and version-specific Zenodo DOI. The 7 November revision expands the limit arguments and clarifies cycle conventions; the main conclusions are unchanged.

[Integral attachments and wall correspondences for K3 bundle moduli](https://bwuebben.github.io/papers/integral-attachments/) calculates complement rings, boundary restrictions, determinant-normalized universal classes and all adjacent wall actions in the marked six-chamber rank-three family. Its exact 24-page manuscript, full abstract, original and version dates of 8 November 2026, public source and Zenodo DOI are recorded in `data/papers.json`. The geometry overview and focused guide distinguish this explicit calculation from general reconstruction with overlap and monodromy input.

[Canonical metrics on singular moduli of K3 bundles](https://bwuebben.github.io/papers/canonical-metrics-singular-k3-moduli/) identifies the harmonic metric with the canonical singular Ricci-flat metric and proves quadratic tangent-cone approximation in holomorphic charts for the specified compact twice-primitive K3 family. The original and separate version dates are 8 November 2026. The exact 17-page PDF and full abstract are available on the paper page. Source, PDF checksum and version-specific Zenodo identity are recorded in `data/papers.json`. Both geometry guides retain the fixed-background and no-bubbling hypotheses and distinguish further derivative and sharpness questions.

[Integral topology and small eigenvalues in Calabi–Yau conifold transitions](https://bwuebben.github.io/papers/cy-conifold-hodge-spectrum/) connects fixed polarized Ricci-flat smoothings to exceptional periods and global quotient harmonic norms, with explicit compact integral topology. Original and separate version dates are 9 November 2026. The full abstract, exact PDF, source commit, checksum and Zenodo identity are in `data/papers.json`. The geometry guides and Calabi–Yau guide distinguish the spectral contribution from the shared foundations and original-side four-node family.

The 9 November 2026 revision of the Calabi–Yau conifold spectrum result separates the conic model law and pointwise metric transfer, expands the finite-node metric and compactness arguments, and places supporting topology and tangent geometry in appendices. The exact revised abstract, source/PDF and version-specific archive identity are recorded in `data/papers.json`.


Papers 23–25, dated 10 November 2026, connect component intersections to small scalar spectra, exceptional periods to the Hodge spectrum of induced-metric nodal threefolds, and node capacities to actual noncommuting HYM flow on trivial bundles over degenerating curves. Their exact abstracts, PDFs, source commits and Zenodo identities are recorded in `data/papers.json`. The geometry overview and focused programme guide distinguish the metric settings and retain the bounded-time and trivial-bundle hypotheses of the flow theorem.


The compact-curve gluing, type-K threefold and all-time curve results extend the Stability & Degeneration guide to actual HYM dynamics on degenerating bases. The guide retains fixed-constraint and small-basin restrictions for the absolute all-time estimate, prescribed product-induced metrics and the rate bound for the type-K result, and marked observations for the curve inverse. Their full abstracts, original and revision dates, exact public PDFs and Zenodo archives are in `data/papers.json`.


## Stability & Degeneration paper atlas

The [paper atlas](https://bwuebben.github.io/research/geometry/quantitative-moduli/atlas/) combines a documented dependency graph, an editorial importance ranking, a rank-versus-follow-on plot, a paper-by-paper explanatory guide and suggested reading paths. The shared site theme supplies typography and light/dark colours; the graph uses supplementary strand colours with labels.

Edit `data/stability-degeneration-atlas.json` for ranking rationales, explanations and source evidence, and `content/stability-degeneration-atlas.html` for the page structure. `tools/stability_atlas.py`, called by the editorial builder, refreshes publication metadata from `data/papers.json`, generates the browser data and renders a complete paper guide that remains readable without JavaScript. The page links to existing paper pages and verified PDF mirrors; it keeps no duplicate manuscripts.

The paper generator uses the series IDs in the atlas data to link each paper directly to its own reading card, independently of rank.

The 34-paper ranking is editorial. Its 56 selected theorem/method arrows and eight optional thematic links retain separate meanings; direct follow-on counts exclude thematic links. Evidence links point to the exact public source commit. A change of ranking date or dependency evidence needs an explicit content review. No framework or npm installation is required to build or serve the atlas. Run `node tools/check-stability-atlas.cjs` after atlas changes; optional DOM interaction checks use an externally installed `jsdom` via `NODE_PATH`.

The focused programme guide opens with a short orientation and three reading routes. Detailed dynamical discussion and the two-factor profile sit in the Dynamics section; qualifications remain beside the relevant results.

The atlas stylesheet scopes every presentation rule to `#main`; only its colour variables live on the page body. This keeps the shared navigation’s native dropdown typography, padding and focus behaviour identical to other pages. Its menu entry is Research Programs → Atlas → Degeneration. The focused guide retains the original wall-crossing illustration and pairs it with three background paragraphs explaining holomorphic bundles, slope stability, the base-versus-moduli distinction and the K3/degenerating-base settings.


The atlas opening pairs two introductory paragraphs with a static sculptural illustration of a vector bundle and changing Hermitian metric contours. The transparent image `assets/illustrations/hermitian-bundle.png` uses the site’s burgundy, brass and teal palette. Its caption identifies it as conceptual artwork; it is not a numerical flow. The two-column hero aligns both halves centrally and stacks below 900 pixels. The former spectral slider and its supporting code have been removed.

The conifold Hodge, nonflat bundle, integral reconstruction and point-defect results extend the programme guide and the atlas. The editorial ranking and source-backed graph distinguish reusable foundations, marked inverse results and the sharp surface concentration law.

Paper 33 adds the continuous potential at the Uhlenbeck boundary, its primitive K3 metric consequences and a sixth reading path. It ranks sixth and has thematic connections to Papers 20 and 32; neither connection is a theorem dependency. The explanation retains the comparison with Feehan and the conditional status of the full ADHM cone-metric identification. The atlas snapshot date and paper totals are generated from its data.

Paper 34, dated 14 November 2026, adds L² Hodge theory and the intersection-cohomology LLV algebra on twice-primitive locally free K3 moduli. The 34-paper atlas places it second, records its two theorem inputs (Papers 15 and 20), and includes a metric-to-Hodge reading path. The complete dimension-eighteen representation remains conditional on the explicit Hodge-structure hypothesis. There are 56 documented dependencies and eight separate thematic links; manuscript metadata and the exact PDF are in `data/papers.json`.

## What a numerical count forgets

[The curve-counting explorer](numerical-count/) compares the rank of a
family with its local determinant, computes local triple denominators for
two circle actions and tests the symmetries of spectral covers. Its
[notes](numerical-count/README.md) identify the source formulas and their
scope. Run `node tools/check-numerical-count.cjs` to verify the model.
The relevant paper pages link to individual experiments through
`research_contexts()` in `tools/update-papers.py`.

## Concentration and particle-mass explorers

`singularity-microscope/` links a late-time concentration model, exact normalized
bubble profiles and a separate ideal-connection completion diagram.
`geometry-particles/` links bundle deformation parameters to leading masses,
scalar scattering and contact/exchange cancellation. The pages share
`assets/scale-explorers.css`; each directory documents its precise source map
and mathematical boundaries. Run `node tools/check-scale-explorers.cjs` for
the exact-model checks and the normal full rebuild for site integration.
