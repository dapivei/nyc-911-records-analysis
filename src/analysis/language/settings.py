"""Settings for the language analysis (src/analysis/language/).

This document contains word list, phrase list and threshold used by the analysis. 
"""
import re
from pathlib import Path

from src.processing import settings as processing_settings

ROOT = Path(__file__).resolve().parents[3]           # project folder
PROCESSED = ROOT / processing_settings.PROCESSED     # data/processed/
OUT = ROOT / "outputs" / "language"
FIGURES = ROOT / "outputs" / "figures" / "language"

WINDOW_START, WINDOW_END = "2001-09-11", "2003-12-31"
MIN_DOCUMENTS = 10          
PER_WORDS = 10_000
N_BOOTSTRAP = 2_000
SEED = 1007

# --- 1. document groups -------------
# Checked in this order; assigns group by the first match on title and description.
DOCUMENT_GROUP_PATTERNS = {
    "public": (r"press release|news release|fact sheet|flyer|brochure|public notice"
               r"|(?<!environmental )\badvisory\b(?! (?:board|committee|council|group|panel))"
               r"|\bfaq\b|frequently asked|newsletter|public meeting|town hall|testimony"
               r"|letter to (?:residents|tenants|building owners)|dear (?:resident|neighbor|tenant)"
               # notices and instructions sent to residents (e.g. during the 114 Liberty Street cleanup)
               r"|\b(?:resident|tenant|occupant)s?\b[^.;]{0,30}\b(?:notice|instructions?|flyer)\b"
               r"|\b(?:notices?|notification) (?:to|for|informing|advising|asking|requiring|requesting|instructing)"
               r" (?:all )?(?:the )?(?:\d+ \w+ )?(?:residents|tenants|occupants)\b"
               r"|\b(?:save items|cleanup|cleaning) (?:list )?(?:deadline|delay) notice\b|\bnotice (?:on|of) missed"),
    "contract": (r"license agreement|change order|invoice|purchase order|\bbid (?:proposal|estimate|form)"
                 r"|\blease\b|certificate of insurance|insurance certificate|subordination"
                 r"|agreement between|contract (?:award|registration|document)|indemnification agreement"
                 r"|\blicen[sc]es?\b|indemnif|insurance|\bagreements?\b|\bcontracts?\b|procurement"),
    "news": r"newspaper|news article|\barticle\b|editorial|daily news|new york times|op-ed",
    "internal": (r"\bmemo\b|memorandum|\be-?mails?\b|meeting (?:minutes|notes)|minutes of|\bdraft\b"
                 r"|talking points|briefing|internal"),
}
# A document is not public if its TITLE says it is internal work on a public document: a memo, draft,
# review, comments, coordination or forwarding of a press release, fact sheet or flyer. 
NOT_PUBLIC_TITLE_PATTERN = (DOCUMENT_GROUP_PATTERNS["internal"]
                            + r"|correspondence|coordination|\breview|comments on|\bedits?\b|\brevision|forwarded"
                            r"|distribution|inquiry regarding|\brequest for\b")

LEGAL_TITLE_PATTERN = r"\blegal\b|\bcounsel\b|attorney|litigation|law department|lawsuit|liabilit|notice of claim"
COMPARED_GROUPS = ["internal", "public", "news"]
GROUP_LABELS = {"internal": "Internal documents", "public": "Public documents",
                "news": "News articles"}

# --- 2. legal attention --------------------------------------------------------
LEGAL_PATTERNS = [
    r"\bliabilit(?:y|ies)\b", r"\bliable\b", r"\blawsuits?\b", r"\blitigation\b",
    r"\bsu(?:ed|ing)\b", r"\blegal action\b", r"\bindemnif\w*", r"\bnegligen\w*",
    r"\bhold harmless\b", r"\bcorporation counsel\b", r"\blaw department\b",
    r"\battorneys?\b", r"\bnotice of claim\b", r"\bplaintiffs?\b", r"\bdefendants?\b",
]
# Standard wording that is not a sign of concern; removed before counting
IGNORED_PHRASES = [
    r"(?:commercial |comprehensive )?general liability", r"environmental impairment liability",
    r"professional liability", r"(?:automobile|auto|excess|umbrella) liability", r"liability insurance",
    r"legal liability and life safety", r"pollution liability",
    r"(?:law department|corporation counsel)\W+(?:[\w.]+[^\w.]+){0,8}?(?:[1tl][0o][0o] church street|59 maiden lane)",
    r"attorneys? (?:and counsell?ors )?at law",
    r"law department[\s\S]{0,60}?osep unit",          # fax header from the Law Department
    r"assumes? no liability whatsoev\w*", r"collision (?:\w+ )?liability",   
]

# --- 2b. reassuring phrases  ----------------------
REASSURANCE_PATTERNS = [
    r"no (?:significant |measurable |elevated |long[-\s]term |public |immediate |known )?health (?:risks?|threats?|hazards?|concerns?|effects?)",
    r"no cause for (?:alarm|concern)",
    r"(?:does|do|did) not (?:pose|present) (?:a |an |any )?(?:significant |serious |immediate |long[-\s]term )?(?:public )?(?:health )?(?:risks?|threats?|hazards?)",
    r"pose[sd]? no (?:significant |serious |immediate |long[-\s]term )?(?:public )?(?:health )?(?:risks?|threats?|hazards?)",
    r"safe to (?:breathe|return|drink|occupy|re-?enter|go back|live)",
    r"(?:air|water|area|neighborhood|building|apartment|school)s? (?:is|are|was|were|remains?|remained) safe",
    r"below (?:the )?(?:epa |osha |ahera |federal |regulatory |health[-\s]based )?(?:standards?|limits?|guidelines?|levels? of (?:public health )?concern|action levels?)",
    r"within (?:the )?(?:acceptable|normal|safe|background) (?:range|levels?|limits?)",
    r"(?:low|minimal|negligible|very low|extremely low) (?:health )?(?:risks?|levels?|concentrations?|exposures?)",
]
NEGATED_BEFORE = re.compile(r"(?:\bnot|n't|\bcannot|\bnever|\bno\s+longer|\bno\s+(?:one|evidence|proof|data)|\bwhether"
                            r"|\bif|\bunless|\bwithout)(?:\s+\S+){0,3}\s*$")

# --- 2c. what the legal words are about ------------------------------------------

LEGAL_THEME_PATTERNS = {
    "litigation preparation": (r"notice of claim|claims? against|retain (?:all|any)|preserv\w+ (?:all|of|and)|\bfoil\b"
                               r"|freedom of information|recovery interview|interview\w* (?:agency )?staff"
                               r"|special litigation|litigation hold|lawsuits? (?:against|filed)|plaintiff"),
    "cleanup contracts and licenses": (r"licens\w+|indemnif\w+|hold harmless|insurance|access agreement"
                                   r"|scope (?:a|b|of work)|cleaning (?:work|program|contract)|procurement|contractor"),
}
LEGAL_THEME_OTHER = "other legal coordination"
# Lab and sampling documents, found by title
LAB_TITLE_PATTERN = r"sampl|result|analys|laborator|\btest|monitor|air quality|\btem\b|\bpcm\b|\bplm\b"

ARCHIVE_KINDS = {   # rough sort of the documents outside the compared groups, by title; checked in this order
    "Lab or sampling results": LAB_TITLE_PATTERN,
    "Letters": r"\bletter|correspond",
    "Reports": r"report",
    "Forms, logs, checklists": r"\bform\b|\blog\b|checklist|inspection|sign.?in|daily",
    "Fax cover sheets": r"\bfax|transmittal|cover sheet",
}
GROUP_KIND_LABELS = {"internal": "Internal memos, emails, notes", "public": "Public documents",
                     "news": "News articles", "contract": "Contracts, licenses, invoices", "legal": "Titled as legal work"}

# Public documents written by federal agencies or Congress rather than the City 
NON_CITY_AUTHOR_PATTERN = r"\bepa\b|environmental protection agency|\bu\.?s\.?\b|federal|atsdr|fema|osha|congress|senat"
CAPPED_WORDS = 5_000        # robustness check: a long document counts as at most this many words

# --- 3. health tone ------------------------------------------------------------
HEALTH_TOPIC_PATTERN = (r"\basbestos\b|\bdust\b|air quality|\bair (?:sampl|monitor|test)\w*|\bexpos\w+"
                        r"|health (?:risks?|effects?|hazards?|concerns?|threats?)|public health|contaminat\w*"
                        r"|\bhazard\w*|\btoxic\w*|\blead (?:paint|dust|levels?|exposure|poisoning)\b|dioxin|\bpcbs?\b"
                        r"|silica|particulate|\bfibers?\b|respirat\w*|asthma|indoor air|\bsmoke\b|pollut\w*")
# Names of agencies and programs are removed before adapted VADER scoring
NAME_PHRASES = [
    r"agency for toxic substances? and disease registry", r"national institute (?:for|of) occupational safety and health",
    r"occupational safety and health administration", r"department of (?:health|environmental protection)",
    r"office of emergency management", r"health and safety (?:plan|program|officer|manager|requirements?)",
    r"hazardous (?:materials?|waste) (?:unit|division|operations|identification|team)",
    r"asbestos hazard emergency response act", r"world trade center (?:disaster|site)",
]
MIN_SENTENCE_LETTER_SHARE = 0.7   # skip sentences that are mostly symbols and digits

PHRASE_MARKERS = [
    (r"no (?:significant |measurable |elevated |long[-\s]term |public |immediate )?health (?:risks?|threats?|hazards?|concerns?|effects?)", "reassurehealth"),
    (r"no cause for (?:alarm|concern)", "reassurehealth"),
    (r"safe to (?:breathe|return|drink|occupy|re-?enter|go back|live)", "safetoreturn"),
    (r"below (?:the )?(?:epa |osha |ahera |federal |regulatory |health[-\s]based )?(?:standards?|limits?|guidelines?|levels? of (?:public health )?concern|action levels?|detection limits?)", "belowlimit"),
    (r"within (?:the )?(?:acceptable|normal|safe|background) (?:range|levels?|limits?)", "belowlimit"),
    (r"non-?detect\w*|not detected|none detected|no asbestos (?:was |were )?(?:detected|found)", "nondetect"),
    (r"background levels?", "backgroundlevel"),
    (r"(?:low|minimal|negligible|no increased|very low|extremely low) (?:risks?|levels?|concentrations?|exposures?)", "lowrisk"),
    (r"(?:risks?|levels?|concentrations?|exposures?)(?: [\w-]+){0,8}? (?:is|are|was|were|remains?|remained) (?:very |extremely )?(?:low|minimal|negligible)", "lowrisk"),
    (r"(?:risks?|levels?|concentrations?|exposures?) (?:very |extremely )?(?:low|minimal|negligible)", "lowrisk"),
    (r"exceed\w*|above (?:the )?(?:epa |osha |ahera |federal |regulatory )?(?:standards?|limits?|action levels?|guidelines?)", "exceedlimit"),
    (r"elevated (?:levels?|concentrations?|readings?|results?)", "elevatedlevel"),
    (r"(?:asbestos|lead|dioxins?|pcbs?|silica|fibers?|contamination) (?:was |were |is |are )?(?:found|detected|present)", "hazardfound"),
    (r"respiratory (?:problems?|symptoms?|illness\w*|distress|complaints?)", "healthharm"),
]
# Scores on VADER's scale (-4 very negative, +4 very positive)
ARCHIVE_WORDS = {
    # reassuring findings
    "reassurehealth": 2.5, "safetoreturn": 2.5, "belowlimit": 2.0, "nondetect": 1.5, "backgroundlevel": 1.0, "lowrisk": 2.0,
    # alarming findings
    "exceedlimit": -2.0, "elevatedlevel": -2.0, "hazardfound": -1.5, "healthharm": -2.0, "detected": -1.0,
    "contaminated": -1.5, "contamination": -1.5, "hazard": -1.5, "hazards": -1.5, "hazardous": -1.5,
    "toxic": -2.0, "carcinogen": -2.0, "carcinogenic": -2.0, "asthma": -1.5,
    # neutral
    "safety": 0.0, "clean": 0.0, "emergency": 0.0, "disaster": 0.0, "attack": 0.0, "terrorist": 0.0,
    "victims": 0.0, "collapse": 0.0, "fire": 0.0, "help": 0.0, "support": 0.0, "relief": 0.0,
    "please": 0.0, "thank": 0.0, "thanks": 0.0, "sincerely": 0.0, "approved": 0.0, "approval": 0.0,
    "respect": 0.0, "care": 0.0, "positive": 0.0, "negative": 0.0, "free": 0.0, "well": 0.0,
    "great": 0.0, "greater": 0.0, "greatest": 0.0, "tragedy": 0.0, "killed": 0.0, "death": 0.0, "dead": 0.0,
}
TONE_LABELS = {"tone_standard": "Standard VADER", "tone_adapted": "VADER adapted to this archive"}
MIN_SENTENCE_WORDS, MAX_SENTENCE_WORDS = 5, 80
