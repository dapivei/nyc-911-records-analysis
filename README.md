# After the Dust: New York City's 9/11 Records

**Organization networks, building testing and official language in the City's 9/11 environmental archive**

*Final project, Programming for Data Science, NYU, Fall 2026*
*Team: Daniela Pinto Veizaga, Beibei Xia, You Fan, Betty Cui*

## Overview

In September 2026, New York City released the records of its environmental response to 9/11: air tests, lab reports, inspections, contracts and internal memos. Survivors and first responders had sought many of these files for almost 25 years.

We turned this release into a clean, linked dataset of **64,385 documents and 230,888 pages**. This lets us study the archive as a whole instead of one document at a time.

## Motivation

The release followed years of demands from first responders, elected officials and families, and the settlement of two lawsuits brought by the advocacy group 9/11 Health Watch.[^1] It includes the "68 boxes" of Department of Environmental Protection (DEP) files.[^1] By the time of the release, more people had died from 9/11-related illnesses than were killed on the day itself.[^3]

News coverage has focused on single documents, such as the Harding memo on possible lawsuits against the City.[^2] The bigger questions about the response cannot be answered from any one document.

## Research questions

| | Question | Main finding | Report |
| --- | --- | --- | --- |
| **RQ1** Organization network | Which organizations were most connected to others in the environmental response, beyond what their page counts predict? How did this change from September 2001 to December 2002? | Raw centrality mostly reflects paperwork volume. Coordinators (Port Authority, Mayor's Office, FDNY) are more central than expected; advocacy groups are barely connected. The number of organizations more central than expected fell from 12 in September 2001 to between 0 and 4 per month in late 2002. | [Network report](docs/02.network_analysis_report.md) |
| **RQ2** Testing across buildings | Which buildings in Lower Manhattan have environmental testing records? Does this depend on distance from the World Trade Center site, building type and size? Did some buildings get testing records earlier than others? | Testing records are concentrated, and fall with distance from the WTC site (64% of buildings within ¼ mile have one, 24% at ½–1 mile). Building type does not predict which buildings have one. Larger buildings are somewhat more likely to have them, but size explains little. Commercial buildings did not get testing records earlier than residential ones. | [Spatial report](docs/03.spatial_analysis_report.md) |
| **RQ3** Internal and public language | How did the City's internal documents differ from its public statements, in attention to legal matters and in tone about health risks? | Internal documents mention legal matters about 2.7 times as often as public documents. As legal attention rose in 2002, public reassurance declined rather than increased. | [Language report](docs/04.language_analysis_report.md) |

All three analyses are complete.

## Key findings

### The archive

* **Our copy is complete.** Our document and page counts match the site's own totals, and every page has the PDF's own text.
* **Two agencies make up most of the archive.** The Department of Education accounts for 52% of documents (mostly one-page school air samples). DEP accounts for 74% of pages. Any archive-wide count is mostly a count of these two agencies' files.
* **The site's dates can be misleading.** The site dates each document by the earliest date in its text, which is often a lab-method date printed on every sheet. By checking dates against document titles, we filled in 6,638 missing dates, corrected 2,670 wrong ones and flagged 1,270 conflicts.
* **Only 65% of pages contain usable text.** 57% of documents with pages carry a litigation stamp, which suggests they were collected for the lawsuits.

### RQ1: Which organizations were most connected to others in the environmental response, beyond what their page counts predict? How did this change from September 2001 to December 2002?

* **Raw centrality mostly reflects paperwork volume.** The NYC Department of Environmental Protection (DEP), the U.S. Environmental Protection Agency (EPA) and the NYC Department of Health and Mental Hygiene (DOHMH) rank the highest, but they also appear on the most pages. To check this, we compared the real network with random networks in which each organization keeps the same number of pages (a null model). Betweenness measures how often an organization links others who are not directly connected. After the adjustment, the city regulators' rank on betweenness drops from the 98th percentile to the 35th. Most of their apparent importance comes from appearing on so many pages.
* **Coordinators stand out.** The organizations that are more central than their page counts predict are coordinators (Port Authority, Mayor's Office, FDNY), a utility and some testing firms. When the model also accounts for whose files each mention comes from, the coordinators' lead gets smaller. Under neither model are regulators or advocacy groups, as groups, clearly above expectation.
* **The network changed sharply at the end of 2001.** Twelve organizations were above the monthly null model in September 2001, compared with 0 to 4 per month from September to December 2002. This describes the written record, not a measured drop in cooperation.
* **Advocacy groups appear in the archive but are barely connected to other organizations.** None of the four advocacy groups has a tie that passes the strict test for more shared-page co-occurrences than expected by chance, while each city regulator has 9 to 23 such ties. This describes their place in the official record, not their real-world importance.
* **Regulators lead advocacy groups, and the evidence for real estate firms is mixed.** Our hypothesis was that regulators and real estate firms are more central than advocacy groups. Regulators rank above advocacy groups, but mostly because they appear on many more pages.

![Organizations above each month's null model, month by month](outputs/figures/network/fig6_monthly_relay.png)

### RQ2: Which buildings in Lower Manhattan have environmental testing records? Does this depend on distance from the World Trade Center site, building type and size? Did some buildings get testing records earlier than others?

* **Testing records are concentrated.** 319 of the 846 Lower Manhattan buildings in the archive (37.7%) have a testing record. The 10 most-named buildings hold 51% of all building–testing-page links, and 5 of 125 tax blocks hold 53%. Block 1-00151 has 278 testing-page links, all from one building, so only 12.5% of its buildings have a record.
* **Coverage falls with distance from the World Trade Center site.** 64% of buildings within ¼ mile have a testing record, 43% at ¼–½ mile and 24% at ½–1 mile (chi-square p < 0.001). This is not adjusted for how often a building appears in the archive.
* **Building type does not predict which buildings have a testing record** (chi-square p = 0.63). Among buildings that have one, office buildings are named on more testing pages than residential ones (median 2 vs 1, Dunn p = 0.017).
* **Larger buildings are somewhat more likely to have a testing record, but size explains little.** Floor area is the only characteristic that stays significant in the regression (odds ratio 1.29 per standard deviation, p = 0.006; pseudo R² = 0.02). In the timing analysis, size stops mattering among buildings named on a similar number of pages, which suggests the size effect largely follows paperwork.
* **Commercial buildings did not get testing records earlier than residential ones.** Residential buildings got their first lab reports earlier (median February vs June 2002), and among buildings named on a similar number of pages there is no difference (log-rank p = 0.95). These dates show when testing appears in the archive, not who decided the order.

![Testing coverage by tax block, and by distance from the World Trade Center site](outputs/figures/spatial/rq2_fig3_map_coverage.png)

### RQ3: How did the City's internal documents differ from its public statements, in attention to legal matters and in tone about health risks?

* **Internal documents mention legal matters about 2.7 times as often as public documents** (95% range: 1.4 to 7.2 times).
* **Legal attention in internal documents rose in 2002.** It went from about 1 legal word per 10,000 words in October and November 2001 to mostly 2.5 to 6 in 2002. It fell in early 2003 and rose again in mid-2003.
* **Public reassurance declined as legal attention rose.** Reassuring phrases such as "below the level of concern" and "no health risk" nearly disappeared from public documents by mid-2002, as the City moved from saying the air was safe to cleaning buildings and homes. About 70% of internal legal words in 2002 appear in documents about that cleanup. Reassurance had already begun to fall in late 2001.
* **Public health statements were not more reassuring than internal ones.** They sounded more negative in 2001, when most of them were written. News articles were the most negative of all.

Full methods, caveats and policy implications are in [`docs/`](docs/).

## Data

| Source | What we use | How we collect it |
| --- | --- | --- |
| [NYC 9/11 Document Portal](https://sept11documents.cityofnewyork.us) (official City release) | One PDF per document | Direct download, or the mirror's bulk ZIP files |
| [911records.org](https://911records.org) (independent mirror) | Document and page metadata, entity and building indexes, catalog changes | Polite scraping: 1 request per second, `robots.txt` respected, identifiable user agent, all responses cached |
| [NYC Open Data](https://opendata.cityofnewyork.us) | Building footprints (BIN → BBL) and tax-block polygons, for RQ2 | API download on the first RQ2 run, cached in `data/raw/external/` |

Data moves through four folders:

| Folder | Contents | In git? |
| --- | --- | --- |
| `data/raw/` | Cached HTML, ZIPs, PDFs and NYC Open Data downloads | No (large; recreated by ingestion and the RQ2 run) |
| `data/interim/` | Output of each ingestion step | No |
| `data/final/` | 7 joinable tables: `documents`, `pages`, `entities`, `entity_mentions`, `buildings`, `building_mentions`, `catalog_changes` | **Yes, with Git LFS** (about 180 MB) |
| `data/processed/` | The same tables, cleaned for analysis | No (one command, about a minute) |

The tables join on three keys:

* `doc_id` + `page`: `doc_id` is the Bates number of the document's first page, for example `NYC-WTC_000000001`.
* `entity_type` + `slug`, or the cleaned `entity_id`.
* `bin`: the building identification number.

Every column is described in the [data dictionary](docs/00.ingestion_report.md#appendix-a-data-dictionary-datafinal).

## Repository structure

```
.
├── README.md                     this file
├── config.py                     ingestion settings: sources, request rate, folders, OCR
├── requirements.txt
├── data/
│   ├── final/                    raw archive as tables (Git LFS)
│   └── processed/                cleaned tables (gitignored, created by src.processing.clean)
├── src/
│   ├── ingestion/                step 0: scrape, download, extract text, build data/final/
│   ├── processing/               step 1: clean dates, text and names; build data/processed/
│   └── analysis/
│       ├── network/              RQ1: organization network, null models, communities, monthly networks
│       ├── spatial/              RQ2: tax blocks, distance from the WTC site, building tests, timing
│       └── language/             RQ3: legal words, reassuring phrases, tone of health sentences
├── notebooks/                    one walkthrough per step: 00 ingestion, 01 processing, 02 network, 03 spatial, 04 language
├── docs/                         one report per step
└── outputs/
    ├── figures/{ingestion,processing,network,spatial,language}/   figures used in the reports
    └── network/                  saved random samples (*.npz) so reruns are fast
```

Each `src/` folder follows the same layout:

* `README.md`
* `settings.py` with every threshold (for ingestion, the root `config.py`)
* an entry point (`run` or `clean`) built from simple DataFrame in, DataFrame out functions
* `figures.py` and `verify.py`

## Getting started

Requirements: Python 3.12+ and [Git LFS](https://git-lfs.com).

```bash
git clone https://github.com/dapivei/nyc-911-records-analysis.git
cd nyc-911-records-analysis
git lfs install && git lfs pull               # download the tables in data/final/
pip install -r requirements.txt
```

Then run each step from the repo root:

```bash
python -m src.ingestion.verify                # check the raw tables
python -m src.processing.clean                # data/final -> data/processed (about a minute)
python -m src.processing.verify
python -m src.analysis.network.run            # RQ1 tables and figures (about 30 min the first time, then minutes)
python -m src.analysis.network.verify
python -m src.analysis.spatial.run            # RQ2 tables and figures (first run downloads NYC Open Data, then works offline)
python -m src.analysis.spatial.verify
jupyter nbconvert --to notebook --execute --inplace notebooks/04.language_analysis.ipynb   # RQ3
```

Each `verify` script ends with "all checks passed". Notebooks run from either `notebooks/` or the repo root.

You only need to rerun the scraper to refresh the archive. It takes several hours at one request per second. See [`src/ingestion/README.md`](src/ingestion/README.md).

## Pipeline and documentation

```
911records.org + City portal
        │  src/ingestion    scrape_site → scrape_docs → get_pdfs → extract_text → build_tables
        ▼
   data/final/  ──────────  src/processing   clean (off-topic documents, dates, stamps, usable text, names)
        ▼
 data/processed/ ─────────  src/analysis/network (RQ1)  ·  spatial (RQ2)  ·  language (RQ3)
        ▼
 outputs/  →  docs/ reports
```

| Step | How to run it | What we found | Walkthrough |
| --- | --- | --- | --- |
| 0. Ingestion | [`src/ingestion/`](src/ingestion/README.md) | [`docs/00.ingestion_report.md`](docs/00.ingestion_report.md) | [`notebooks/00.data_ingestion.ipynb`](notebooks/00.data_ingestion.ipynb) |
| 1. Processing | [`src/processing/`](src/processing/README.md) | [`docs/01.processing_report.md`](docs/01.processing_report.md) | [`notebooks/01.process_pipeline.ipynb`](notebooks/01.process_pipeline.ipynb) |
| 2. Network (RQ1) | [`src/analysis/network/`](src/analysis/network/README.md) | [`docs/02.network_analysis_report.md`](docs/02.network_analysis_report.md) | [`notebooks/02.network_centrality.ipynb`](notebooks/02.network_centrality.ipynb) |
| 3. Spatial (RQ2) | [`src/analysis/spatial/`](src/analysis/spatial/README.md) | [`docs/03.spatial_analysis_report.md`](docs/03.spatial_analysis_report.md) | [`notebooks/03.spatial_testing_patterns.ipynb`](notebooks/03.spatial_testing_patterns.ipynb) |
| 4. Language (RQ3) | [`src/analysis/language/`](src/analysis/language/README.md) | [`docs/04.language_analysis_report.md`](docs/04.language_analysis_report.md) | [`notebooks/04.language_analysis.ipynb`](notebooks/04.language_analysis.ipynb) |

## Reproducibility

* **All settings in one place.** Thresholds, date rules, the study window and sample sizes are in each step's `settings.py` (for ingestion, `config.py`).
* **Raw data is never edited.** `data/final/` is a faithful copy of the sources. Cleaned dates and names sit next to the originals (`site_date` / `doc_date`, `slug` / `entity_id`), and the original page text stays in `data/final/`.
* **Each step checks itself.** Each `verify.py` tests the cleaning rules on small hand-made inputs with known answers. It also checks the real tables against independent recounts: keys, joins, row counts and the site's own totals.
* **Fixed randomness.** Null models and bootstrap samples use fixed seeds and are saved, so results and figures are identical on rerun.
* **Known issues are documented.** Each report has a caveats section, and `src/ingestion/verify.py` lists open scraping issues with their counts.

## Responsible use

* The records are public, but they name private individuals (signatories, residents, workers) and include their addresses. Our analyses report only organizations, buildings and aggregate counts, not people.
* A network tie means two organizations were named on the same page. It does not mean they communicated or shared responsibility. Each report explains what its measures can and cannot show.
* Our scraper respects the mirror's `robots.txt`, rate limits and human verification checks.

## Acknowledgments

We thank:

* the City of New York, for the [9/11 Document Portal](https://sept11documents.cityofnewyork.us);
* the maintainers of [911records.org](https://911records.org), whose indexes this project builds on;
* 9/11 Health Watch, whose litigation led to the release.

## References

[^1]: NYC Office of the Mayor, ["25 Years Later, Mamdani Administration Opens City's 9/11 Records to the Public and Settles Multi-Year Legal Battle"](https://www.nyc.gov/mayors-office/news/2026/09/25-years-later--mamdani-administration-opens-city-s-9-11-records), 8 September 2026.
[^2]: CBS News, ["NYC officials release unseen 9/11 documents about air quality following the attacks"](https://cbsnews.com/news/9-11-air-quality-documents-records-nyc), September 2026.
[^3]: CNN via Fox5 Vegas, ["Newly released 9/11 records reveal officials misled the public about the air quality after the attacks"](https://www.fox5vegas.com/2026/09/10/newly-released-911-records-reveal-officials-misled-public-about-air-quality-after-attacks/), 10 September 2026, quoting Mayor Mamdani.