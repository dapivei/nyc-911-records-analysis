"""Settings for the RQ2 spatial analysis (src/analysis/spatial/).

Every threshold, code list and pattern used by the analysis lives here, so it is fixed before results are
seen and can be cited in the report.
"""
from pathlib import Path

import config
from src.processing import settings as processing_settings

PROCESSED = processing_settings.PROCESSED            # data/processed/ (output of src.processing.clean)
EXTERNAL = config.EXTERNAL                           # data/raw/external/: cached NYC Open Data downloads
OUT = Path("outputs") / "spatial"                    # tables (csv, gitignored)
FIGURES = Path("outputs") / "figures" / "spatial"    # png figures

SEED = 911                                           # jitter in figures, verification samples

# --- study set ------------------------------------------------------------------------------------
# one row per BIN building inside settings.LOWER_MANHATTAN_BBOX of src/processing (in_lower_manhattan).
# Lot-level (BBL) rows are left out: some are the same place as a BIN building.
CHARACTERISTICS = ["building_area_sqft", "floors", "year_built", "total_units", "residential_units"]
CHARACTERISTIC_LABELS = {"building_area_sqft": "Floor area", "floors": "Floors", "year_built": "Year built",
                         "total_units": "Units", "residential_units": "Residential units"}
# logistic regression: units are left out (Spearman 0.6-0.95 with floor area); area enters as log1p
MODEL_VARIABLES = ["building_area_sqft", "floors", "year_built"]

# --- building types from PLUTO building-class codes (first letter, plus condominium R-codes) --------------
OFFICE_CONDO = {"RB"}
COMMERCIAL_CONDO = {"RK", "RC", "R5", "R7", "R8"}
HOTEL_CONDO = {"RH"}
RESIDENTIAL_CONDO = {"R1", "R2", "R3", "R4", "R6", "R9", "RD", "RR"}
MIXED_CONDO = {"RM", "RX", "RZ"}
TYPE_ORDER = ["Office", "Retail / Commercial", "Hospitality", "Residential", "Mixed-use", "Other"]
TYPE_GROUP = {"Office": "Commercial", "Retail / Commercial": "Commercial", "Hospitality": "Commercial",
              "Residential": "Residential", "Mixed-use": "Mixed", "Other": "Other", "Unknown": "Unknown"}

# --- tax blocks (NYC Open Data, downloaded once and cached) --------------------------------------------
FOOTPRINTS_URL = "https://data.cityofnewyork.us/resource/5zhs-2jue.json"     # building footprints: BIN -> BBL
TAX_BLOCKS_URL = "https://data.cityofnewyork.us/resource/akq4-haa2.geojson?$limit=50000"   # tax-block polygons
CROSSWALK_FILE = EXTERNAL / "bin_to_bbl_lower_manhattan.csv"
TAX_BLOCKS_FILE = EXTERNAL / "manhattan_tax_blocks.geojson"
CRS_FEET = 2263                                      # NY State Plane Long Island (US feet): undistorted maps
MIN_BLOCK_BUILDINGS = 3      # a block's coverage with 1-2 buildings can only be 0, 50 or 100%: flagged, left out of rho
TOP_BLOCKS = 20              # 03.1's scatter: the blocks with most testing-page associations
TOP_RANKED = 10              # map side panel: blocks ranked and numbered on the map

# --- distance from the World Trade Center site --------------------------------------------------------------
WTC_LATLON = (40.7115, -74.0134)                     # 9/11 Memorial
WTC_BLOCK = "1-00058"                                # block 58 = WTC site (BBL 1000580001)
EARTH_RADIUS_MI = 3958.8
DISTANCE_BINS = [0, 0.25, 0.5, 1.0, float("inf")]    # miles; left-closed
DISTANCE_LABELS = ["< ¼ mi", "¼–½ mi", "½–1 mi", "> 1 mi"]
LANDMARKS = {                                        # (lat, lon), map labels for orientation only
    "Battery Park City": (40.7150, -74.0166), "Wall St": (40.7066, -74.0092), "City Hall": (40.7128, -74.0060),
    "Battery Park": (40.7033, -74.0170), "Tribeca": (40.7190, -74.0090),
}

# --- timing: first lab or sampling report per building ----------------------------------------------------
TIMING_START, TIMING_END = "2001-09-11", "2003-12-31"
# testing documents are found by title (lower case)
LAB_TITLE = r"sampl|result|analys|laborator|\btest|monitor|air quality|\btem\b|\bpcm\b|\bplm\b"
INSPECTION_TITLE = r"inspection|survey|assessment"   # broader measure = lab titles + these
# date-proxy check: a printed sampling date ("Date Sampled 11/06/01") within 60 characters after its label
SAMPLE_DATE_LABEL = (r"(?:date\s*(?:of\s*)?(?:sampl\w*|collect\w*)|sampl\w*\s*date|collect\w*\s*(?:on|date)"
                     r"|date\s*sampled|date\s*collected|sampled\s*on|sampling\s*date)")
DATE_PATTERN = (r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}"
                r"|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4})")
SIZE_LABELS = ["Small", "Medium", "Large"]           # thirds of floor area
PAPERWORK_LABELS = ["Few pages", "Some pages", "Many pages"]   # thirds of n_pages (all pages naming the building)
TIMING_GROUPS = ["Commercial", "Residential", "Mixed"]

# --- map colour classes -----------------------------------------------------------------------------
COUNT_BINS = [0, 1, 11, 26, 51, 101, 251, float("inf")]    # left-closed
COUNT_LABELS = ["0", "1–10", "11–25", "26–50", "51–100", "101–250", "251+"]
COVERAGE_BINS = [-0.001, 0, 0.25, 0.5, 0.75, 1.0]           # right-closed: 0 is its own class
COVERAGE_LABELS = ["0%", "1–25%", "26–50%", "51–75%", "76–100%"]
