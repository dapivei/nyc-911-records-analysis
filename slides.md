---
theme: neversink
title: 'After the Dust · Reading NYC’s 9/11 records as data'
layout: cover
color: black
routerMode: hash
colorSchema: light
transition: slide-left
mdc: true
---

<div class="absolute inset-0 cover-photo" style="background-image: linear-gradient(90deg, rgba(10,10,10,.92) 0%, rgba(10,10,10,.75) 45%, rgba(10,10,10,.25) 100%), url('https://commons.wikimedia.org/wiki/Special:FilePath/FEMA_-_4235_-_Photograph_by_Andrea_Booher_taken_on_09-28-2001_in_New_York.jpg?width=1920');"></div>

<div class="relative z-10">

<div class="text-sm tracking-widest uppercase opacity-70 mb-2">DS-GA 1007 · Programming for Data Science · Fall 2026</div>

# After the Dust

<div class="text-2xl font-light mt-2 mb-8 max-w-[34rem] leading-snug">Reading New York City’s 9/11 records as data: networks, testing and official language</div>

**Daniela Pinto Veizaga · Beibei Xia · You Fan · Betty Cui**

</div>

<div class="photo-credit absolute bottom-3 left-14 z-10 text-white/70">Ground Zero, 28 Sep 2001 · Andrea Booher / FEMA · public domain</div>

<!--
0:00–0:10. Title. One sentence: "In September the City finally released its 9/11 environmental records. We turned them into data."
Timing plan (10:00): 0:00–2:00 everything before RQ1 (story, questions, pipeline, code, paperwork) · 2:00–4:40 RQ1 network · 4:40–7:10 RQ2 testing · 7:10–9:30 RQ3 language · 9:30–10:00 conclusion, open questions, links. Backup slides after “Thank you” (including the archive ladder, the date fix and the cleaning explorer).
-->

---
layout: two-cols-title
columns: is-5
color: white
---

:: title ::

# 8 September 2026: the City opens its 9/11 records

:: left ::

<div class="relative h-[355px] rounded-xl overflow-hidden photo-frame">
<img src="https://commons.wikimedia.org/wiki/Special:FilePath/September_17_2001_Ground_Zero_04.jpg?width=1400" class="w-full h-full object-cover" alt="Aerial view of Ground Zero and damaged surrounding buildings, 17 September 2001" />
</div>
<div class="photo-credit mt-1">Ground Zero, 17 Sep 2001 · U.S. Navy (Eric J. Tilford) · public domain</div>

:: right ::

<div class="grid grid-cols-2 gap-3 mt-1">
<div v-click class="stat">
<div class="stat-n">~170,000</div>
<div class="stat-l">pages on air quality, health concerns and the City’s response, in the first release</div>
</div>
<div v-click class="stat">
<div class="stat-n">68 boxes</div>
<div class="stat-l">of Department of Environmental Protection files, part of the release</div>
</div>
<div v-click class="stat">
<div class="stat-n">2 lawsuits</div>
<div class="stat-l">brought by 9/11 Health Watch, settled with the release</div>
</div>
<div v-click class="stat stat-warn">
<div class="stat-n">More deaths</div>
<div class="stat-l">from 9/11-related illnesses than on the day itself</div>
</div>
</div>

<div v-click class="mt-4 text-[15px] leading-snug">
Coverage focused on <b>single documents</b> (e.g. the Harding memo on possible lawsuits). We read the release <b class="text-sky-700">as data</b>.
</div>

<div class="source-line">Sources: NYC Office of the Mayor, 8 Sep 2026 · CBS News · CNN, Sep 2026</div>

<!--
0:10–0:45. The story in one breath: Sep 18, 2001 "safe to breathe" → EPA Inspector General: not enough data to say so → a 2001 liability memo → the City said it had no records → 68 boxes found at DEP during the lawsuit → Sep 8, 2026 portal and settlement.
Point: the news reads one memo at a time. Our questions need the whole archive.
-->

---
layout: top-title
color: white
---

:: title ::

# Three questions no single document can answer

:: content ::

<div class="grid grid-cols-3 gap-4 mt-1">
<div v-click class="rq-card border-sky-500">
<div class="rq-tag bg-sky-600">RQ1 · Network</div>

### Who connected the recorded response?
Which organizations are named across the different parts of the record beyond their paperwork volume, and when did that change?

<div class="rq-h"><b>H1</b> Regulators and real-estate firms are more central than advocacy groups.</div>
<div class="status done">✓ Done</div>
</div>
<div v-click class="rq-card border-emerald-500">
<div class="rq-tag bg-emerald-600">RQ2 · Spatial</div>

### Where did testing go?
Which Lower Manhattan buildings have testing records, and how soon did they get them?

<div class="rq-h"><b>H2</b> Commercial and large buildings got testing records earlier than residential and small ones.</div>
<div class="status done">✓ Done</div>
</div>
<div v-click class="rq-card border-amber-500">
<div class="rq-tag bg-amber-600">RQ3 · Language</div>

### Internal and public language
How did the City's internal documents differ from its public statements, in attention to legal matters and in tone about health risks?

<div class="rq-h"><b>H3</b> Internal documents mention legal matters more often, legal attention rises over time, and public statements sound more reassuring than internal ones.</div>
<div class="status done">✓ Done</div>
</div>
</div>

<div v-click class="mt-5 text-center text-[16px]">Reading the archive as data also shows its <b>limits</b>: whose files were released, and who is missing from them.</div>

<!--
0:45–1:05. Read the three questions only; the hypotheses are on the cards.
-->

---
layout: section
color: sky
---

# 1 · From scanned pages to a dataset

How we built, cleaned and checked the archive

<!--
Click straight through.
-->

---
layout: top-title
color: white
---

:: title ::

# One pipeline, from scraped pages to answers

:: content ::

<PipelineExplorer />

<div class="text-center text-[12.5px] mt-2 opacity-75">every step ships with a <b>README</b> (how to run it) · a <b>report</b> (what it found) · a <b>notebook</b> (walkthrough) · a <b>verify.py</b> (checks)</div>

<!--
1:05–1:25. One pass left to right: scrape the site → read each page’s text (99.6% from the PDFs’ own text layer) → clean → check → analyse. Every step is a folder with a README, a report, a notebook and a verify.py.
If asked about cleaning: backup slides (dates, cleaning explorer).
-->

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# Modular code: every step is a module you can run or import

:: left ::

<CodeMap class="mt-1" />

:: right ::

<div class="space-y-1.5 text-[12px] mt-1 tight">
<div v-click class="py-row"><b>Structure</b> one folder per step · small functions with type hints and docstrings · one <code>settings.py</code> per step</div>
<div v-click class="py-row"><b>Text</b> compiled regular expressions (<code>re</code>) · <code>pathlib</code> · f-strings · comprehensions</div>
<div v-click class="py-row"><b>Data</b> pandas <code>merge</code> · <code>groupby</code> · <code>explode</code> · <code>str.extract</code> · NumPy vectorization</div>
<div v-click class="py-row"><b>Speed</b> <code>ProcessPoolExecutor</code> in parallel · <code>scipy.sparse</code> matrices · cached HTML · resumable steps · saved samples</div>
<div v-click class="py-row"><b>Trust</b> <code>assert</code>-based checks on toy inputs and real recounts · fixed seeds (<code>np.random.default_rng</code>) · <code>with</code> blocks for files and workers</div>
</div>

<div v-click class="snippet mt-2">
<div class="snippet-h">One real function: the RQ2 map’s numbers, per tax block (<span class="mono">spatial/geography.py</span>)</div>

```python
def block_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Per tax block: study buildings, buildings with testing,
    testing-page associations, coverage."""
    return (df.dropna(subset=["tax_block"]).groupby("tax_block")
        .agg(n_buildings=("bin", "nunique"),
             n_tested=("has_testing", "sum"),
             test_pages=("n_test_pages", "sum"))
        .assign(coverage=lambda d: d["n_tested"] / d["n_buildings"])
        .sort_values("test_pages", ascending=False).reset_index())
```

</div>

<!--
1:25–1:40. Hover one bar: "every step is a package you can run or import; 130 assert checks." Last click, one sentence on the function: type hints, a docstring, one pandas chain (groupby, named aggregation, a lambda), no loops; it builds the table behind the RQ2 map.
-->

---
layout: top-title
color: white
---

:: title ::

# Before any result: here, a count measures paperwork first

:: content ::

<div class="grid grid-cols-4 gap-3 mt-1">
<div v-click class="stat"><div class="stat-n">52%</div><div class="stat-l">of documents are one-page school air samples (Dept. of Education)</div></div>
<div v-click class="stat"><div class="stat-n">74%</div><div class="stat-l">of pages are DEP’s files, and 79% of the pages that name an organization</div></div>
<div v-click class="stat"><div class="stat-n">57%</div><div class="stat-l">of documents carry a litigation stamp: released because of the lawsuits</div></div>
<div v-click class="stat stat-warn"><div class="stat-n">65%</div><div class="stat-l">of pages are usable prose; the rest are lab tables and forms</div></div>
</div>

<div class="text-[14px] font-bold mt-4 mb-1">So every analysis corrects for paperwork</div>
<div class="grid grid-cols-3 gap-3 text-[14px]">
<div v-click class="mini-card"><b>RQ1</b> compares each organization with random networks that keep its page count (null models).</div>
<div v-click class="mini-card"><b>RQ2</b> compares buildings named on a similar number of pages.</div>
<div v-click class="mini-card"><b>RQ3</b> counts words per 10,000, on usable pages only, with 95% bootstrap ranges.</div>
</div>

<div v-click class="takeaway mt-4 text-[14px]">Every result describes <b>the released record</b>: a shared page is not communication, no testing record is not “not tested”, and a document date stands in for the event date.</div>

<!--
1:40–2:00. Say only the idea, not every number: "Most of the archive is one kind of paperwork from one agency, so a raw count mostly measures paperwork. Each question corrects for that: null models, comparing similar paperwork, rates per 10,000 words." Then RQ1.
-->

---
layout: section
color: amber
---

# 2 · RQ1: Who connected the recorded response?

A network of organizations named on the same pages

<!--
Click straight through.
-->

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# Who appears central in the records?

:: left ::

<img src="@figures/slides/s_pages_vs_ties.png" class="fig h-[330px] mx-auto" alt="Pages naming each organization vs organizations it is tied to" />
<div class="caption">Each dot is one organization. More pages → more ties.</div>

:: right ::

<div class="text-[17px] leading-snug space-y-3 mt-1">
<div>Two organizations named on the <b>same page</b> = one tie.<br><span class="text-[14px] text-[#52514e]">1,591 organizations · 18,998 documents. Same page ≠ working together.</span></div>
<div v-click class="stat"><div class="stat-l">Highest-ranked in the raw network</div><div class="stat-n">DEP · EPA · DOHMH</div><div class="stat-l">EPA is federal; the city regulators are DEP, DOHMH, DOB and HPD.</div></div>
<div v-click class="stat stat-warn"><div class="stat-n">But…</div><div class="stat-l">they are also the organizations <b>named most often</b>. A high rank can simply mean more paperwork.</div></div>
</div>

<!--
2:00–2:50 (about 50 s).
We first asked which organizations look central. Two organizations are tied when they are named on the same page. That is co-occurrence in the archive, not communication.
DEP, EPA and DOHMH rank highest. Careful with the word "regulators": EPA is a federal agency; our city-regulator group is DEP, DOHMH, DOB and HPD.
But look at the chart: the more pages an organization is named on, the more organizations it is tied to (Spearman 0.44). A high rank can simply mean a lot of paperwork.
-->

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# How much does mention frequency explain?

:: left ::

<img src="@figures/slides/s_raw_vs_beyond_volume.png" class="fig h-[330px] mx-auto" alt="Betweenness percentile before and after holding mention frequency fixed" />
<div class="caption">Raw rank vs rank once mention frequency is held fixed (global model).</div>

:: right ::

<div class="text-[16px] leading-snug space-y-3 mt-1">
<div class="mini-card"><b>Our check:</b> keep how often each organization is named, shuffle who appears with whom (100 random networks).</div>
<div v-click class="stat"><div class="stat-n">98 → 35</div><div class="stat-l">city regulators’ median rank drops</div></div>
<div v-click class="stat stat-warn"><div class="stat-n">Coordinators</div><div class="stat-l">Port Authority, Mayor’s Office and FDNY stay high</div></div>
<div v-click class="text-[14px] text-[#52514e]">Shuffling only within each agency’s own files, their lead shrinks too.</div>
</div>

<!--
2:50–3:50 (about 60 s).
We keep every organization's page count fixed and shuffle who appears with whom, 100 times. This global model shows how central an organization would be from volume alone.
On the chart, the blue lines are city regulators: their median rank falls from the 98th to the 35th percentile. A high raw rank is not the same as being more connected than the model expects.
Who stands out instead? Coordinators: the Port Authority, the Mayor's Office and FDNY.
Then a second model shuffles only within each agency's own files; 79% of organization pages come from DEP's files. Under that model the coordinators' lead shrinks, because much of it comes from being named across several agencies' files.
As groups, neither the regulators nor the advocacy groups are clearly above expectation under either model.
-->

---
layout: top-title
color: white
---

:: title ::

# How did the recorded network change?

:: content ::

<img src="@figures/slides/s_connectors_per_month.png" class="fig h-[255px] mx-auto" alt="Organizations above each month's random model, September 2001 to December 2002" />
<div class="caption">Organizations more central than that month’s random model (named on ≥ 20 pages that month, above 95% of 100 random networks).</div>

<div class="grid grid-cols-3 gap-3 mt-2 text-[15px] leading-snug">
<div v-click class="mini-card"><b>12 → 0</b>, with the main break in <b>December 2001</b>: emergency → clean-up.</div>
<div v-click class="mini-card mini-accent">A change in the <b>record</b>, not proof that cooperation fell.</div>
<div v-click class="mini-card" style="background:#fdf5f1;border-left:4px solid var(--warn)"><b>Advocacy groups:</b> in the text, but no ties beyond chance. Their place in the record, not their real importance.</div>
</div>

<!--
3:50–4:40 (about 50 s).
Finally, time. We built one network per month, each with its own random model. An organization counts in a month if it is named on at least 20 pages that month and beats 95% of that month's 100 random networks.
In September 2001, 12 organizations met that bar; by December 2002, none. The main break, in December 2001, is found by the data and coincides with the hand-off from emergency to clean-up.
This is a change in how the record links organizations, not proof that cooperation fell.
Last point: advocacy groups appear in the text, but none has a tie more frequent than chance under the strict test. That describes their place in the official record, not their real importance.
-->

---
layout: section
color: emerald
---

# 3 · RQ2: Where did testing go?

Which buildings have testing records, and how soon

<!--
Click straight through.
-->

---
layout: two-cols-title
columns: is-7
color: white
---

:: title ::

# RQ2 · Where did testing go?

:: left ::

<img src="@figures/spatial/rq2_fig3_map_coverage.png" class="fig w-full" alt="Share of each tax block's buildings with a testing record, and coverage by distance from the WTC site" />
<div class="caption">846 buildings in 125 tax blocks. Coverage = share of buildings named on ≥ 1 testing page.</div>

:: right ::

<div class="rq-h mb-3"><b>H2</b> Commercial and large buildings got testing records earlier than residential and small ones.</div>

<div class="space-y-2 text-[14px] leading-snug">
<div v-click class="learn"><b>Distance matters most:</b> 64% of buildings within ¼ mile of the WTC site have a testing record, 24% at ½–1 mile.</div>
<div v-click class="learn"><b>Building type does not:</b> 34–45% in every type.</div>
<div v-click class="learn"><b>Size, a little:</b> larger floor area raises the odds (×1.29 per SD), but explains almost nothing.</div>
<div v-click class="learn"><b>H2 not supported:</b> residential buildings got first lab reports <i>earlier</i> (Feb vs Jun 2002); among buildings named on similar numbers of pages, no difference by type or size.</div>
</div>

<div v-click class="takeaway mt-3 text-[13px]">Testing records follow <b>proximity and paperwork</b>, not building type. Distance is not yet adjusted for paperwork.</div>

<!--
4:40–5:50. "319 of 846 Lower Manhattan buildings appear in testing records. The clearest pattern is distance: coverage drops from 64% near the site to 24% half a mile to a mile away. Building type makes no difference (chi-square p = 0.63). Bigger buildings are slightly more likely to appear. And commercial buildings were not tested earlier." The next two slides show why.
Caveat if asked: "no record" is not "not tested"; the archive is mostly DEP's files.
-->

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# RQ2 · Distance, size, or paperwork?

:: left ::

<img src="@figures/spatial/rq2_fig4_block_volume_vs_coverage.png" class="fig w-full" alt="Testing pages per tax block against the share of its buildings with a testing record" />
<div class="caption">Each dot is a tax block: testing pages (links) against coverage.</div>

:: right ::

<div class="space-y-2 text-[13.5px] leading-snug">
<div v-click class="learn"><b>Why tax blocks?</b> Most buildings are named on 0–1 testing pages, too sparse to map one by one. Every building (BIN) matched exactly one parcel (BBL), and every parcel one block.</div>
<div v-click class="learn"><b>Volume vs coverage depends on which blocks:</b> among the 20 most-documented blocks, ρ = 0.13 (p = 0.59), since one building can carry a block’s links (1-00151: 278 links, 13% coverage). Across all 78 blocks with ≥ 3 buildings and ≥ 1 link, ρ = 0.52 (p &lt; 0.001).</div>
<div v-click class="learn"><b>Size:</b> odds ratio 1.29 per SD of log floor area (95% CI 1.08–1.55, p = 0.006), but pseudo R² = 0.02: size explains about 2%.</div>
<div v-click class="limit"><b>Not done yet:</b> distance has not been adjusted for paperwork. That is our first open question.</div>
</div>

<!--
5:50–6:30. Why blocks (one sentence). Then the two ρ's: in the 20 busiest blocks one building can carry a block’s links, so volume and coverage look unrelated (0.13); across all 78 blocks, better-documented blocks have higher coverage (0.52), the paperwork effect again. Size: real but explains about 2%. End on what is not done: distance is not yet adjusted for paperwork.
-->

---
layout: top-title
color: white
---

:: title ::

# RQ2 · Who got a first lab report sooner?

:: content ::

<img src="@figures/spatial/rq2_fig7_testing_timing.png" class="fig h-[270px] mx-auto" alt="Share of buildings with a first lab or sampling report, by month after 9/11" />

<div class="grid grid-cols-4 gap-3 mt-3 text-[13.5px]">
<div v-click class="mini-card"><b>Commercial vs residential</b><br>log-rank p = 0.069 overall</div>
<div v-click class="mini-card mini-accent"><b>… same paperwork</b><br>p = 0.95 within thirds of pages</div>
<div v-click class="mini-card"><b>Large vs small</b><br>p &lt; 0.001 overall</div>
<div v-click class="mini-card mini-accent"><b>… same paperwork</b><br>p = 0.28 within thirds of pages</div>
</div>

<div v-click class="takeaway mt-3 text-[13px]">Residential buildings got first reports <b>earlier</b> (median Feb vs Jun 2002), much of it from the EPA residential clean-up that residents requested. Among buildings named on few pages none has a lab report; on many pages, about half do, whatever their size.</div>

<!--
6:30–7:10. Left panel: commercial vs residential, right: large vs small. Overall, large buildings were faster (p < 0.001); held to similar paperwork, neither type (p = 0.95) nor size (p = 0.28) matters. Residential buildings were actually earlier, much of it from the EPA clean-up residents requested.
If asked: dates show when testing appears in the archive, not who decided the order; with inspection and survey forms added, p = 0.84 and 0.41.
-->

---
layout: section
color: violet
---

# 4 · RQ3: Internal and public language

Legal words, reassuring phrases and tone in the City's own documents

<!--
Click straight through.
-->

---
layout: two-cols-title
columns: is-7
color: white
---

:: title ::

# RQ3 · How did internal and public documents differ?

:: left ::

<img src="@figures/language/archive_document_types.png" class="fig w-full mt-14" alt="Documents in the archive by type, with internal documents, public documents and news articles highlighted" />
<div class="caption">We compare the three colored groups. Sept 2001 – Dec 2003, readable pages only.</div>

:: right ::

<div class="text-[13px] leading-snug space-y-1.5">
<div class="mini-card"><b>Question.</b> How did the City's internal documents differ from its public statements, in attention to legal matters and in tone about health risks?</div>
<div class="rq-h"><b>Hypothesis</b> Internal documents mention legal matters more often, legal attention rises over time, and public statements sound more reassuring than internal ones.</div>
<div v-click class="learn"><b>Legal words:</b> 15 legal words selected from the Loughran–McDonald dictionary (liability, lawsuit, attorney…), measured by counting the number of legal words per 10,000 words, after removing boilerplate.</div>
<div v-click class="learn"><b>Reassurance:</b> phrases saying a health risk is low or absent (“no health risk”, “safe to return”, “below the standard”, “low levels”), per 10,000 words, skipped when negated (“not safe”).</div>
<div v-click class="learn"><b>Tone:</b> VADER sentiment of health sentences, −1 (sounds dangerous) to +1 (sounds safe), standard and adapted.<br><b>Adapted VADER:</b> agency names removed, phrases like “below the standard” scored as reassuring and “exceeds the standard” as alarming, and everyday words like “disaster” and “help” set to 0.</div>
<div v-click class="text-[12px] text-[#52514e]">95% ranges from 2,000 resamples of documents.</div>
</div>

<!--
7:10–7:50. The question and hypothesis, then the data: the archive is mostly lab results; we compare internal memos and emails (1,509 documents), public statements (111) and news (218). Public documents are few, so their ranges are wide.
Then the three measures. VADER is a standard sentiment tool built for everyday English, so we also built a version adapted to this archive (lists in settings.py). We report both.
If asked: boilerplate removed before counting legal words includes insurance "liability" clauses and Law Department fax headers. Reassurance is skipped when a negation or question comes within 40 characters before.
-->

---
layout: two-cols-title
columns: is-7
color: white
---

:: title ::

# RQ3 · Legal words and reassuring phrases

:: left ::

<img src="@figures/language/legal_and_reassurance_slide.png" class="fig w-full" alt="Legal words in internal documents by month, and reassuring phrases in public documents by quarter, with 95% ranges" />
<div class="caption">Internal memos, emails and briefings (1,509 documents) vs press releases, fact sheets and notices to residents (111). Per 10,000 words.</div>

:: right ::

<div class="space-y-3 text-[15.5px] leading-snug mt-2">
<div v-click class="learn"><b>More legal attention internally:</b> internal documents use legal words 2.7× as often as public ones (95% range 1.4–7.2).</div>
<div v-click class="learn"><b>Legal related content rose in 2002:</b> from about 1 per 10,000 words in fall 2001 to 2.5–6 in 2002. About 70% came from documents about the City and EPA program, started in May 2002, to clean apartments near Ground Zero (contracts, licenses, insurance).</div>
<div v-click class="learn"><b>Public reassurance declined:</b> phrases like “no health risk” went from 6.1 to 0 per 10,000 words by mid-2002, as the City moved from “the air is safe” to cleaning homes.</div>
</div>

<div v-click class="takeaway mt-4 text-[15px]">Legal attention rose and public reassurance fell <b>over the same period</b>.</div>

<!--
7:50–8:50. Point at the two panels: top, legal words in internal documents rising through 2002 (the shaded band is the apartment clean-up program); bottom, reassuring phrases in public documents falling to zero by mid-2002. About 70% of internal legal words in 2002 come from clean-up documents.
If asked: public documents end in March 2003; the 2003 spike is the federal collapse investigation and evidence preservation.
-->

---
layout: top-title
color: white
---

:: title ::

# RQ3 · Tone of health sentences

:: content ::

<img src="@figures/language/health_tone_over_time.png" class="fig h-[365px] mx-auto" alt="Average tone of health sentences by quarter for internal documents, public documents and news articles, adapted VADER, with 95% ranges" />

<div class="grid grid-cols-2 gap-4 mt-4 text-[16px] leading-snug">
<div v-click class="learn"><b>News articles</b> were the most negative about health risks throughout.</div>
<div v-click class="learn"><b>Public vs internal:</b> public documents were <i>not</i> more reassuring, in either version of VADER.</div>
</div>

<!--
8:50–9:30. Adapted VADER by quarter. Green: news is the most negative throughout. Orange: public documents start below internal in fall 2001 and rise toward neutral in 2002, but with only 10 to 25 public documents per quarter the band is wide and overlaps blue in most quarters.
If asked, all quarters together: public minus internal is −0.06 with standard VADER and −0.03 with adapted VADER (range includes 0). Neither says public sounded safer.
-->

---
layout: top-title
color: white
---

:: title ::

# Conclusion: what the hypotheses survived

:: content ::

<div class="space-y-3 text-[14.5px] leading-snug mt-1">
<div v-click class="learn"><b>H1 · Network</b> <span class="verdict v-mixed">raw lead real, explained by volume</span><br>Regulators rank above advocacy groups, but mostly because they are named on more pages: after the null-model adjustment their betweenness percentile falls from 98 to 35. Advocacy groups have no tie more frequent than chance.</div>
<div v-click class="learn"><b>H2 · Testing</b> <span class="verdict v-no">not supported</span><br>Commercial buildings were not tested earlier (log-rank p = 0.95 among buildings named on similar numbers of pages). <b>Distance</b> matters most: 64% of buildings within ¼ mile of the WTC site have a testing record, 24% at ½–1 mile.</div>
<div v-click class="learn"><b>H3 · Language</b> <span class="verdict v-yes">legal talk inside: supported</span> <span class="verdict v-mixed">rise in 2002: partly</span> <span class="verdict v-no">more reassuring tone in public: not supported</span><br>As internal legal attention rose in 2002, public reassurance declined.</div>
</div>

<div v-click class="takeaway mt-4 text-[14px]"><b>Two threads run through all three.</b> Raw counts mostly track <b>paperwork and whose files were released</b>. And the <b>clean-up</b> shows up twice: the Law Department’s rise in the network runs through clean-up contracts and licenses, and about 70% of internal legal words in 2002 come from clean-up documents (agreement, not independent proof).</div>

<!--
9:30–9:45. Read only the verdict chips, one line each, then one sentence for the two threads (paperwork; the clean-up).
-->

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# What the records can’t show, and what we still don’t know

:: left ::

<div class="text-[15px] font-bold text-rose-700 mb-2">What the record can’t show</div>
<div class="space-y-2 text-[14px] leading-snug">
<div v-click class="limit">A shared page is <b>not</b> communication or responsibility.</div>
<div v-click class="limit">No testing record is <b>not</b> “not tested”: testing by EPA, owners or private firms may be missing.</div>
<div v-click class="limit">Timing is <b>not</b> cause: legal words rising and reassurance falling together does not show one drove the other.</div>
<div v-click class="limit">It is mostly <b>DEP’s view</b>, and the <b>affected public</b> is largely missing from it.</div>
</div>

:: right ::

<div class="text-[15px] font-bold text-sky-700 mb-2">Open questions</div>
<div class="space-y-2 text-[14px] leading-snug">
<div v-click class="learn">Does testing still cluster near the WTC site once <b>paperwork is held fixed</b>?</div>
<div v-click class="learn">Did the <b>lab results</b> change as public reassurance fell? (compare the values on result sheets with the standards)</div>
<div v-click class="learn">Would the network and testing patterns hold in <b>other agencies’ files</b> (EPA, owners, private firms)?</div>
<div v-click class="learn">Data fixes still open: 234 ID-only documents, the building-link gap, a <b>document-type label</b> to separate memos from forms.</div>
</div>


:: default ::

<div v-click class="policy">For policy, not a finding: recovery needs an owner as clear as the emergency, the public a seat in the record, and disaster records released <b>across all agencies</b>, because whose files are released changes what the record appears to say.</div>

<!--
9:45–9:55. Point at the two columns: one limit and one open question aloud (distance not yet adjusted for paperwork), then the policy line.
-->

---
layout: cover
color: black
---

<div class="absolute inset-0 cover-photo" style="background-image: linear-gradient(90deg, rgba(10,10,10,.94) 0%, rgba(10,10,10,.86) 60%, rgba(10,10,10,.7) 100%), url('https://commons.wikimedia.org/wiki/Special:FilePath/Wtc-photo.jpg?width=1920');"></div>

<div class="relative z-10">

# Thank you

<div class="text-[15px] font-light mt-1 mb-4 opacity-90">Questions? Everything behind these slides is open: scan, click, or pick a step.</div>

<ProjectLinks />

<div class="text-[10px] opacity-60 max-w-[52rem] leading-relaxed mt-4">
Photos (public domain, U.S. federal government): Andrea Booher / FEMA · U.S. Navy, Eric J. Tilford · NOAA.
Sources: NYC Office of the Mayor, “25 Years Later, Mamdani Administration Opens City’s 9/11 Records to the Public”, 8 Sep 2026 · CBS News · CNN, Sep 2026.
Data: NYC 9/11 Document Portal and the 911records.org mirror.
</div>

</div>

<!--
9:55–10:00. Point to the QR codes: the left one opens the full report (README + reports 00–04, 69 pages), the middle one the repository. If someone asks how a result was computed, hover that step on the right: its folder, the command that reproduces it, and its notebook. Backup slides follow.
-->

---
layout: section
color: slate
---

# Backup

For questions

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# Backup · How sure are we?

:: left ::

<img src="@figures/network/fig7_bootstrap_betweenness_ranks.png" class="fig h-[340px] mx-auto" alt="Bootstrap intervals of betweenness rank" />
<div class="caption">100 document bootstraps: DEP is rank 1 in every resample, DOHMH rank 3–4.</div>

:: right ::

<img src="@figures/network/fig5_observed_vs_null.png" class="fig mt-6" alt="Observed vs expected centrality" />
<div class="caption">Observed vs. expected centrality from 100 frequency-preserving null networks.</div>

<div class="takeaway mt-4 text-[13px]">“Every regulator above every advocacy group”: 100% of resamples on degree, 94% on betweenness. Median real-estate firm above median advocacy group: only 39%.</div>

---
layout: two-cols-title
columns: is-6
color: white
---

:: title ::

# Backup · How do we know the data is right?

:: left ::

<div class="space-y-2 text-[13px]">
<div class="py-row"><b>Ingestion</b> every document has all its pages; Bates numbers consistent; entity links equal the site’s own counts for 15,583 of 15,586 entities</div>
<div class="py-row"><b>Processing</b> raw documents = kept + removed; dates in range; date rules tested on hand-made titles; <code>has_usable_text</code> recomputed from settings</div>
<div class="py-row"><b>Network</b> metrics on toy graphs with hand-computed answers; edge weights recounted from raw mentions; null model keeps both degree sequences</div>
<div class="py-row"><b>Spatial</b> distance, BIN → tax block and coverage on toy inputs with known answers; 19 checks recompute the reported RQ2 numbers</div>
<div class="py-row warn-row"><b>Known issues, written down</b> 234 ID-only documents; lost change type; <code>building_mentions</code> undercount</div>
</div>

:: right ::

<img src="@figures/network/fig9_whose_files.png" class="fig h-[350px] mx-auto" alt="Share of each organization's pages from DEP's own files" />
<div class="caption">79% of pages naming an organization come from DEP’s files; coordinators are named across agencies.</div>

---
layout: top-title
color: white
---

:: title ::

# Backup · The archive, from the release down to one page

:: content ::

<ArchiveAnatomy />

<!--
Backup. Walk down the ladder: release → collections (the 68 boxes: 71% of all pages) → folders → one real page.
-->

---
layout: top-title
color: white
---

:: title ::

# Backup · The site’s dates invent history

:: content ::

<img src="@figures/slides/s_dates_per_year.png" class="fig h-[285px] mx-auto" alt="Documents per year before and after the date correction" />

<div class="grid grid-cols-3 gap-3 mt-3 text-[14px]">
<div v-click class="mini-card"><b>The bug.</b> The site dates a document by the <i>earliest</i> date in its text: a lab-method date, a fax clock, a mention of 9/11.</div>
<div v-click class="mini-card"><b>The fix.</b> Cross-check with the title’s month and year; drop dates repeated across documents that never match.</div>
<div v-click class="mini-card mini-accent"><b>1994: 198 → 20 docs.</b> 6,638 dates filled in, 2,670 replaced, 1,270 flagged.</div>
</div>

<!--
Backup. The 1994 spike is asbestos results from 2001–2003 that print a 1994 NIOSH method date on every sheet. Without this, any time series has events that never happened.
-->

---
layout: top-title
color: white
---

:: title ::

# Backup · Cleaning, step by step

:: content ::

<CleaningExplorer />

<!--
Backup. Interactive, one tab per fix (the date fix was the slide before). Page text: stamps removed from the text, kept as data. Usable text: move the words slider to show why 40%.
-->
