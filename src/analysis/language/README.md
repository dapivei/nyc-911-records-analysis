# Language analysis: from `data/processed/` to `outputs/language/`

This step compares how the City wrote about **legal risk** and **health risk** in its internal documents and in its public-facing documents, from September 11, 2001 to December 31, 2003. It asks: when legal attention rose in the City's internal documents, did public reassurance increase, remain the same, or decline?

It uses three measures:
1. **Legal words** (liability, lawsuit, attorney, Law Department…) per 10,000 words.
2. **Reassuring phrases** ("no health risk", "safe to return", "below the standard"…) per 10,000 words.
3. **Tone of health sentences**, scored with VADER, a standard sentiment tool, from −1 (sounds dangerous) to +1 (sounds safe).

Results and their interpretation are in [`docs/04.language_analysis_report.md`](../../../docs/04.language_analysis_report.md). The step-by-step walkthrough is [`notebooks/04.language_analysis.ipynb`](../../../notebooks/04.language_analysis.ipynb).

## How to run

```bash
# after processing (data/processed/ exists), from the repo root:
jupyter nbconvert --to notebook --execute --inplace notebooks/04.language_analysis.ipynb   # tables and figures
python -m src.analysis.language.measures                                                      # tables only
```

The notebook takes about 2 minutes. Most of that is scoring about 22,000 health sentences and the bootstrap.

Every step is a plain function you can import in a notebook (`from src.analysis.language import measures, figures, settings`).

## Files

| File | Role |
| --- | --- |
| `settings.py` | Every word list, phrase list and threshold: study window, document groups, legal words, reassuring phrases, health topics, VADER additions, bootstrap size and seed |
| `measures.py` | The analysis: loads pages, sorts documents into groups, counts words and phrases, scores sentences, computes rates with 95% ranges; `run()` writes every table |
| `figures.py` | Figures 1–6 (static PNG, matplotlib) |

## What the analysis does, in order

**1. Sort documents into groups** (`classify_documents`). The archive has no label saying "internal" or "public", so each document is sorted by the kind of document named in its title and description:
* **internal:** memos, emails, meeting notes, briefings, drafts;
* **public:** press releases, fact sheets, public health advisories, public meeting materials, letters, notices and instructions to residents;
* **news:** newspaper clippings the City kept.

A memo, draft, review or comments about a press release or fact sheet is internal work, so it is never counted as public (`settings.NOT_PUBLIC_TITLE_PATTERN`). Documents whose title is about legal work are left out, so the internal group is not chosen *because* it talks about law. Contracts, licenses, insurance and indemnification documents are left out too: their legal wording is mostly standard text.

**2. Load pages** (`load_pages`). Only pages with readable text (`has_usable_text`) dated September 11, 2001 to December 31, 2003, in the three groups.

**3. Count legal words** (`count_legal_words`). The words in `settings.LEGAL_PATTERNS`, after removing standard wording that is not a sign of worry (`settings.IGNORED_PHRASES`: insurance clauses, law-firm letterheads, agency addresses, fax headers, product disclaimers). Reference for the word list: the [Loughran–McDonald Dictionary](https://sraf.nd.edu/loughranmcdonald-master-dictionary/).

**4. Count reassuring phrases** (`count_reassuring_phrases`). The phrases in `settings.REASSURANCE_PATTERNS`. A phrase is skipped when a negation or question comes just before it ("it is **not** safe to return", "**whether** the air is safe").

**5. Score health sentences** (`health_sentences`). Every sentence about a health hazard (asbestos, dust, air quality, exposure…) is scored twice:
* with standard VADER;
* with VADER adapted to this archive: archive-specific phrases ("below the standard", "exceeds the standard", "not detected") become marker words with a score, and agency names ("Office of Emergency Management") are removed.

Scanned gibberish and sentences shorter than 5 or longer than 80 words are skipped.

**6. Rates and comparisons with 95% ranges** (`rate_table`, `tone_table`, `compare_legal`, `compare_tone`). Each number is recomputed 2,000 times on a random redraw of the documents (bootstrap, seed 1007). Pages and sentences from the same document are always drawn together. Group differences use the 95% range of the difference.

**7. Checks** (`public_reassurance_checks`, `legal_words_by_theme`). Public reassurance is recomputed with long documents capped at 5,000 words and with City-written documents only. Legal words in internal documents are sorted by what the document is about: cleanup contracts and licenses, preparing for lawsuits, or other.

**8. Hand checks** (`legal_matches_in_context`, `reassuring_matches_in_context`). Draw 30 random matches with the text around them, for reading by hand.

## Outputs

**`outputs/language/`** (tables, csv). CSV files are gitignored and regenerated by `measures.run()`.

| File | Content |
| --- | --- |
| `legal_by_group.csv` | Legal words per 10,000 words, by group |
| `h1_legal_internal_vs_public.csv` | How many times more often internal documents mention legal matters than public ones (H1) |
| `h2_legal_internal_monthly.csv` | Legal words in internal documents, by month; each month covers that month and its two neighbors (H2) |
| `legal_internal_quarterly.csv` | Legal words in internal documents, by quarter |
| `reassuring_by_group.csv` | Reassuring phrases per 10,000 words, by group |
| `inside_vs_public_by_quarter.csv` | Legal words (internal) next to reassuring phrases (each group), by quarter |
| `public_reassurance_checks.csv` | Public reassurance by quarter, three ways (all, long documents capped, City-written only) |
| `legal_words_by_theme.csv` | Legal words in internal documents by quarter and theme |
| `tone_by_group.csv`, `tone_by_quarter.csv` | Average tone of health sentences, both VADER versions |
| `h3_tone_public_vs_internal.csv` | Public minus internal tone, both VADER versions (H3) |
| `tone_examples.csv` | Random sample of clearly safe-sounding and clearly dangerous-sounding sentences |
| `archive_overview.csv` | All cleaned documents by kind (Figure 1) |
| `legal_word_check.csv`, `reassuring_phrase_check.csv` | 30 random matches each, with the text around them, for reading by hand (drawn with `legal_matches_in_context` and `reassuring_matches_in_context`, not by `run()`) |

**`outputs/figures/language/`**

| Figure | Shows |
| --- | --- |
| `archive_document_types` | Documents in the archive, by type (Figure 1) |
| `legal_talk_by_group` | Legal words by document group (Figure 2) |
| `legal_talk_over_time` | Legal words in internal documents, by month (Figure 3) |
| `health_tone_over_time` | Tone of health sentences, by quarter (Figure 4) |
| `tone_check` | Tone difference between public and internal documents (Figure 5) |
| `inside_vs_public` | Legal words and reassuring phrases, by quarter (Figure 6) |

## Changing things

| To change | Edit |
| --- | --- |
| Which documents count as internal, public or news | `settings.DOCUMENT_GROUP_PATTERNS`, `NOT_PUBLIC_TITLE_PATTERN`, `LEGAL_TITLE_PATTERN` |
| The legal word list, or the standard wording removed first | `settings.LEGAL_PATTERNS`, `IGNORED_PHRASES` |
| The reassuring phrase list, or the negations that skip a phrase | `settings.REASSURANCE_PATTERNS`, `NEGATED_BEFORE` |
| Which sentences count as about health | `settings.HEALTH_TOPIC_PATTERN` |
| The VADER additions | `settings.PHRASE_MARKERS`, `ARCHIVE_WORDS`, `NAME_PHRASES` |
| The study window, minimum documents per cell, bootstrap size or seed | `settings.WINDOW_START`, `WINDOW_END`, `MIN_DOCUMENTS`, `N_BOOTSTRAP`, `SEED` |

Then re-run the notebook. If you change a list, say so in the report.

## Full pipeline at a glance

```
scrape_site → scrape_docs → get_pdfs → extract_text → build_tables → verify → figures   (src/ingestion → data/final/)
          → clean → verify → figures                                                    (src/processing → data/processed/)
          → measures.run → figures                                                      (src/analysis/language → outputs/language/, outputs/figures/language/)
```
