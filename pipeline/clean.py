"""
FaithMap data pipeline — clean.py
Reads raw Pew Research CSV from data/raw/, outputs three JSON files to data/processed/.
"""

import os
import json
import glob
import pandas as pd
import numpy as np

# ─── Paths ──────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE, "data", "raw")
OUT_DIR = os.path.join(BASE, "data", "processed")
STATIC_DIR = os.path.join(BASE, "static")

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

# ─── Country → ISO 3166-1 alpha-3 mapping ───────────────────────────────────
# Extended fallback map for non-standard names found in Pew data
NAME_TO_ISO3 = {
    # A
    "Afghanistan": "AFG", "Albania": "ALB", "Algeria": "DZA",
    "Andorra": "AND", "Angola": "AGO", "Antigua and Barbuda": "ATG",
    "Argentina": "ARG", "Armenia": "ARM", "Australia": "AUS",
    "Austria": "AUT", "Azerbaijan": "AZE",
    # B
    "Bahamas": "BHS", "The Bahamas": "BHS", "Bahrain": "BHR",
    "Bangladesh": "BGD", "Barbados": "BRB", "Belarus": "BLR",
    "Belgium": "BEL", "Belize": "BLZ", "Benin": "BEN",
    "Bhutan": "BTN", "Bolivia": "BOL", "Bosnia and Herzegovina": "BIH",
    "Bosnia-Herzegovina": "BIH", "Botswana": "BWA", "Brazil": "BRA",
    "Brunei": "BRN", "Brunei Darussalam": "BRN", "Bulgaria": "BGR",
    "Burkina Faso": "BFA", "Burundi": "BDI",
    # C
    "Cambodia": "KHM", "Cameroon": "CMR", "Canada": "CAN",
    "Cape Verde": "CPV", "Cabo Verde": "CPV",
    "Central African Republic": "CAF", "Chad": "TCD", "Chile": "CHL",
    "China": "CHN", "Colombia": "COL", "Comoros": "COM",
    "Congo": "COG", "Republic of the Congo": "COG",
    "Congo, Republic of the": "COG",
    "Democratic Republic of the Congo": "COD",
    "Congo, Democratic Republic of the": "COD",
    "Congo DR": "COD", "DR Congo": "COD",
    "Costa Rica": "CRI", "Croatia": "HRV", "Cuba": "CUB",
    "Cyprus": "CYP", "Czech Republic": "CZE", "Czechia": "CZE",
    # D
    "Denmark": "DNK", "Djibouti": "DJI", "Dominica": "DMA",
    "Dominican Republic": "DOM",
    # E
    "East Timor": "TLS", "Timor-Leste": "TLS", "Ecuador": "ECU",
    "Egypt": "EGY", "El Salvador": "SLV", "Equatorial Guinea": "GNQ",
    "Eritrea": "ERI", "Estonia": "EST", "Eswatini": "SWZ",
    "Swaziland": "SWZ", "Ethiopia": "ETH",
    # F
    "Fiji": "FJI", "Finland": "FIN", "France": "FRA",
    # G
    "Gabon": "GAB", "Gambia": "GMB", "The Gambia": "GMB",
    "Georgia": "GEO", "Germany": "DEU", "Ghana": "GHA",
    "Greece": "GRC", "Grenada": "GRD", "Guatemala": "GTM",
    "Guinea": "GIN", "Guinea-Bissau": "GNB", "Guyana": "GUY",
    # H
    "Haiti": "HTI", "Honduras": "HND", "Hungary": "HUN",
    # I
    "Iceland": "ISL", "India": "IND", "Indonesia": "IDN",
    "Iran": "IRN", "Iraq": "IRQ", "Ireland": "IRL",
    "Israel": "ISR", "Italy": "ITA", "Ivory Coast": "CIV",
    "Cote d'Ivoire": "CIV", "Côte d'Ivoire": "CIV",
    # J
    "Jamaica": "JAM", "Japan": "JPN", "Jordan": "JOR",
    # K
    "Kazakhstan": "KAZ", "Kenya": "KEN", "Kiribati": "KIR",
    "Kosovo": "XKX", "Kuwait": "KWT", "Kyrgyzstan": "KGZ",
    # L
    "Laos": "LAO", "Latvia": "LVA", "Lebanon": "LBN",
    "Lesotho": "LSO", "Liberia": "LBR", "Libya": "LBY",
    "Liechtenstein": "LIE", "Lithuania": "LTU", "Luxembourg": "LUX",
    # M
    "Madagascar": "MDG", "Malawi": "MWI", "Malaysia": "MYS",
    "Maldives": "MDV", "Mali": "MLI", "Malta": "MLT",
    "Marshall Islands": "MHL", "Mauritania": "MRT",
    "Mauritius": "MUS", "Mexico": "MEX",
    "Micronesia": "FSM", "Federated States of Micronesia": "FSM",
    "Moldova": "MDA", "Monaco": "MCO", "Mongolia": "MNG",
    "Montenegro": "MNE", "Morocco": "MAR", "Mozambique": "MOZ",
    "Myanmar": "MMR", "Burma": "MMR",
    # N
    "Namibia": "NAM", "Nauru": "NRU", "Nepal": "NPL",
    "Netherlands": "NLD", "New Zealand": "NZL", "Nicaragua": "NIC",
    "Niger": "NER", "Nigeria": "NGA", "North Korea": "PRK",
    "North Macedonia": "MKD", "Macedonia": "MKD", "Norway": "NOR",
    # O
    "Oman": "OMN",
    # P
    "Pakistan": "PAK", "Palau": "PLW", "Palestine": "PSE",
    "Palestinian Territories": "PSE", "Panama": "PAN",
    "Papua New Guinea": "PNG", "Paraguay": "PRY", "Peru": "PER",
    "Philippines": "PHL", "Poland": "POL", "Portugal": "PRT",
    # Q
    "Qatar": "QAT",
    # R
    "Romania": "ROU", "Russia": "RUS", "Russian Federation": "RUS",
    "Rwanda": "RWA",
    # S
    "Saint Kitts and Nevis": "KNA", "Saint Lucia": "LCA",
    "Saint Vincent and the Grenadines": "VCT",
    "Samoa": "WSM", "San Marino": "SMR",
    "Sao Tome and Principe": "STP", "Saudi Arabia": "SAU",
    "Senegal": "SEN", "Serbia": "SRB", "Seychelles": "SYC",
    "Sierra Leone": "SLE", "Singapore": "SGP",
    "Slovakia": "SVK", "Slovenia": "SVN",
    "Solomon Islands": "SLB", "Somalia": "SOM",
    "South Africa": "ZAF", "South Korea": "KOR",
    "Republic of Korea": "KOR", "South Sudan": "SSD",
    "Spain": "ESP", "Sri Lanka": "LKA", "Sudan": "SDN",
    "Suriname": "SUR", "Sweden": "SWE", "Switzerland": "CHE",
    "Syria": "SYR",
    # T
    "Taiwan": "TWN", "Tajikistan": "TJK", "Tanzania": "TZA",
    "Thailand": "THA", "Togo": "TGO", "Tonga": "TON",
    "Trinidad and Tobago": "TTO", "Tunisia": "TUN",
    "Turkey": "TUR", "Türkiye": "TUR", "Turkmenistan": "TKM",
    "Tuvalu": "TUV",
    # U
    "Uganda": "UGA", "Ukraine": "UKR",
    "United Arab Emirates": "ARE", "UAE": "ARE",
    "United Kingdom": "GBR", "UK": "GBR",
    "United States": "USA", "United States of America": "USA", "US": "USA",
    "Uruguay": "URY", "Uzbekistan": "UZB",
    # V
    "Vanuatu": "VUT", "Venezuela": "VEN", "Vietnam": "VNM",
    # Y
    "Yemen": "YEM",
    # Z
    "Zambia": "ZMB", "Zimbabwe": "ZWE",
}

# Regional aggregates to drop
REGIONAL_AGGREGATES = {
    "World", "Global", "Sub-Saharan Africa", "North Africa",
    "Middle East-North Africa", "Middle East", "Europe", "Asia",
    "Asia-Pacific", "Americas", "North America", "Latin America",
    "Latin America-Caribbean", "Caribbean", "Central Asia",
    "East Asia", "South Asia", "Southeast Asia", "Oceania",
    "Western Europe", "Eastern Europe", "Central Europe",
    "Northern Europe", "Southern Europe",
    "East Asia-Pacific", "South/Southeast Asia",
    "North Africa-Middle East", "Central/Eastern Europe",
}

# Country → region mapping
COUNTRY_REGION = {
    # Africa
    "DZA": "Africa", "AGO": "Africa", "BEN": "Africa", "BWA": "Africa",
    "BFA": "Africa", "BDI": "Africa", "CMR": "Africa", "CPV": "Africa",
    "CAF": "Africa", "TCD": "Africa", "COM": "Africa", "COG": "Africa",
    "COD": "Africa", "DJI": "Africa", "EGY": "Africa", "GNQ": "Africa",
    "ERI": "Africa", "SWZ": "Africa", "ETH": "Africa", "GAB": "Africa",
    "GMB": "Africa", "GHA": "Africa", "GIN": "Africa", "GNB": "Africa",
    "CIV": "Africa", "KEN": "Africa", "LSO": "Africa", "LBR": "Africa",
    "LBY": "Africa", "MDG": "Africa", "MWI": "Africa", "MLI": "Africa",
    "MRT": "Africa", "MUS": "Africa", "MAR": "Africa", "MOZ": "Africa",
    "NAM": "Africa", "NER": "Africa", "NGA": "Africa", "RWA": "Africa",
    "STP": "Africa", "SEN": "Africa", "SLE": "Africa", "SOM": "Africa",
    "ZAF": "Africa", "SSD": "Africa", "SDN": "Africa", "TZA": "Africa",
    "TGO": "Africa", "TUN": "Africa", "UGA": "Africa", "ZMB": "Africa",
    "ZWE": "Africa", "SYC": "Africa",
    # Americas
    "ATG": "Americas", "ARG": "Americas", "BHS": "Americas",
    "BRB": "Americas", "BLZ": "Americas", "BOL": "Americas",
    "BRA": "Americas", "CAN": "Americas", "CHL": "Americas",
    "COL": "Americas", "CRI": "Americas", "CUB": "Americas",
    "DMA": "Americas", "DOM": "Americas", "ECU": "Americas",
    "SLV": "Americas", "GRD": "Americas", "GTM": "Americas",
    "GUY": "Americas", "HTI": "Americas", "HND": "Americas",
    "JAM": "Americas", "MEX": "Americas", "NIC": "Americas",
    "PAN": "Americas", "PRY": "Americas", "PER": "Americas",
    "KNA": "Americas", "LCA": "Americas", "VCT": "Americas",
    "SUR": "Americas", "TTO": "Americas", "USA": "Americas",
    "URY": "Americas", "VEN": "Americas",
    # Asia-Pacific
    "AFG": "Asia-Pacific", "AUS": "Asia-Pacific", "BGD": "Asia-Pacific",
    "BTN": "Asia-Pacific", "BRN": "Asia-Pacific", "KHM": "Asia-Pacific",
    "CHN": "Asia-Pacific", "FJI": "Asia-Pacific", "IND": "Asia-Pacific",
    "IDN": "Asia-Pacific", "JPN": "Asia-Pacific", "KAZ": "Asia-Pacific",
    "KIR": "Asia-Pacific", "PRK": "Asia-Pacific", "KOR": "Asia-Pacific",
    "KGZ": "Asia-Pacific", "LAO": "Asia-Pacific", "MYS": "Asia-Pacific",
    "MDV": "Asia-Pacific", "MHL": "Asia-Pacific", "FSM": "Asia-Pacific",
    "MNG": "Asia-Pacific", "MMR": "Asia-Pacific", "NPL": "Asia-Pacific",
    "NZL": "Asia-Pacific", "PAK": "Asia-Pacific", "PLW": "Asia-Pacific",
    "PNG": "Asia-Pacific", "PHL": "Asia-Pacific", "WSM": "Asia-Pacific",
    "SGP": "Asia-Pacific", "SLB": "Asia-Pacific", "LKA": "Asia-Pacific",
    "TWN": "Asia-Pacific", "TJK": "Asia-Pacific", "THA": "Asia-Pacific",
    "TLS": "Asia-Pacific", "TON": "Asia-Pacific", "TKM": "Asia-Pacific",
    "TUV": "Asia-Pacific", "UZB": "Asia-Pacific", "VUT": "Asia-Pacific",
    "VNM": "Asia-Pacific", "WSM": "Asia-Pacific",
    # Europe
    "ALB": "Europe", "AND": "Europe", "ARM": "Europe", "AUT": "Europe",
    "AZE": "Europe", "BLR": "Europe", "BEL": "Europe", "BIH": "Europe",
    "BGR": "Europe", "HRV": "Europe", "CYP": "Europe", "CZE": "Europe",
    "DNK": "Europe", "EST": "Europe", "FIN": "Europe", "FRA": "Europe",
    "GEO": "Europe", "DEU": "Europe", "GRC": "Europe", "HUN": "Europe",
    "ISL": "Europe", "IRL": "Europe", "ITA": "Europe", "XKX": "Europe",
    "LVA": "Europe", "LIE": "Europe", "LTU": "Europe", "LUX": "Europe",
    "MLT": "Europe", "MDA": "Europe", "MCO": "Europe", "MNE": "Europe",
    "NLD": "Europe", "MKD": "Europe", "NOR": "Europe", "POL": "Europe",
    "PRT": "Europe", "ROU": "Europe", "RUS": "Europe", "SMR": "Europe",
    "SRB": "Europe", "SVK": "Europe", "SVN": "Europe", "ESP": "Europe",
    "SWE": "Europe", "CHE": "Europe", "UKR": "Europe", "GBR": "Europe",
    # Middle East-North Africa (MENA)
    "BHR": "Middle East-North Africa", "IRN": "Middle East-North Africa",
    "IRQ": "Middle East-North Africa", "ISR": "Middle East-North Africa",
    "JOR": "Middle East-North Africa", "KWT": "Middle East-North Africa",
    "LBN": "Middle East-North Africa", "OMN": "Middle East-North Africa",
    "PSE": "Middle East-North Africa", "QAT": "Middle East-North Africa",
    "SAU": "Middle East-North Africa", "SYR": "Middle East-North Africa",
    "TUR": "Middle East-North Africa", "ARE": "Middle East-North Africa",
    "YEM": "Middle East-North Africa",
}

# Country tier classification
LARGE_COUNTRIES = {
    "USA", "RUS", "CAN", "CHN", "BRA", "AUS", "IND", "KAZ", "DZA",
    "SAU", "MEX", "IDN", "SDN", "LBY", "IRN", "MNG", "PER", "TCD",
    "NER", "AGO", "MLI", "ZAF", "COL", "ETH", "BOL", "MRT", "EGY",
    "TZA", "NGA", "VEN", "NAM", "PAK", "MOZ", "TUR", "CHL", "ZMB",
    "MMR", "AFG", "SOM", "ARG", "COD",
}

SMALL_COUNTRIES = {
    "SGP", "BHR", "LUX", "MLT", "MDV", "ATG", "BRB", "COM", "DMA",
    "GRD", "KNA", "LCA", "VCT", "MHL", "FSM", "NRU", "PLW", "TUV",
    "KIR", "TON", "WSM", "VUT", "SLB", "FJI", "STP", "CPV", "MDV",
    "MCO", "AND", "LIE", "SMR", "GNB", "SYC", "MUS",
}

# Religion column aliases (maps many Pew CSV column variants → canonical name)
RELIGION_ALIASES = {
    "christian": "Christianity", "christians": "Christianity",
    "christianity": "Christianity", "christian %": "Christianity",
    "muslim": "Islam", "muslims": "Islam", "islam": "Islam",
    "muslim %": "Islam",
    "hindu": "Hinduism", "hindus": "Hinduism", "hinduism": "Hinduism",
    "buddhist": "Buddhism", "buddhists": "Buddhism", "buddhism": "Buddhism",
    "jewish": "Judaism", "jews": "Judaism", "judaism": "Judaism",
    "folk": "Folk", "folk religions": "Folk", "folk religion": "Folk",
    "traditional": "Folk", "ethnic": "Folk",
    "sikh": "Sikhism", "sikhs": "Sikhism", "sikhism": "Sikhism",
    "other": "Other", "other religions": "Other", "other religion": "Other",
    "unaffiliated": "Unaffiliated", "none": "Unaffiliated",
    "no religion": "Unaffiliated", "non-religious": "Unaffiliated",
    "religiously unaffiliated": "Unaffiliated",
}

RELIGION_ORDER = [
    "Christianity", "Islam", "Hinduism", "Buddhism", "Judaism",
    "Folk", "Sikhism", "Other", "Unaffiliated",
]

# Approximate UN 2020 population by ISO3 (millions) used as fallback
UN_POP_2020 = {
    "AFG": 38928, "ALB": 2838, "DZA": 43851, "AND": 77, "AGO": 32866,
    "ATG": 98, "ARG": 45196, "ARM": 2963, "AUS": 25499, "AUT": 9006,
    "AZE": 10139, "BHS": 393, "BHR": 1702, "BGD": 164689, "BRB": 287,
    "BLR": 9449, "BEL": 11590, "BLZ": 397, "BEN": 12123, "BTN": 772,
    "BOL": 11673, "BIH": 3281, "BWA": 2588, "BRA": 212559, "BRN": 437,
    "BGR": 6948, "BFA": 20903, "BDI": 11891, "CPV": 556, "KHM": 16719,
    "CMR": 26546, "CAN": 37742, "CAF": 4830, "TCD": 16426, "CHL": 19116,
    "CHN": 1439324, "COL": 50883, "COM": 870, "COG": 5518, "COD": 89561,
    "CRI": 5094, "HRV": 4105, "CUB": 11326, "CYP": 1207, "CZE": 10709,
    "DNK": 5792, "DJI": 988, "DMA": 72, "DOM": 10847, "ECU": 17643,
    "EGY": 102334, "SLV": 6486, "GNQ": 1403, "ERI": 3546, "EST": 1327,
    "SWZ": 1160, "ETH": 114964, "FJI": 896, "FIN": 5541, "FRA": 65274,
    "GAB": 2226, "GMB": 2417, "GEO": 3989, "DEU": 83784, "GHA": 31073,
    "GRC": 10423, "GRD": 113, "GTM": 17916, "GIN": 13133, "GNB": 1968,
    "GUY": 787, "HTI": 11403, "HND": 9905, "HUN": 9660, "ISL": 341,
    "IND": 1380004, "IDN": 273524, "IRN": 83993, "IRQ": 40223,
    "IRL": 4938, "ISR": 8656, "ITA": 60462, "CIV": 26378, "JAM": 2961,
    "JPN": 126476, "JOR": 10203, "KAZ": 18777, "KEN": 53771,
    "KIR": 119, "PRK": 25779, "KOR": 51269, "XKX": 1775, "KWT": 4271,
    "KGZ": 6524, "LAO": 7276, "LVA": 1886, "LBN": 6825, "LSO": 2142,
    "LBR": 5058, "LBY": 6871, "LIE": 38, "LTU": 2722, "LUX": 626,
    "MDG": 27692, "MWI": 19130, "MYS": 32366, "MDV": 541, "MLI": 20251,
    "MLT": 441, "MHL": 59, "MRT": 4650, "MUS": 1272, "MEX": 128933,
    "FSM": 115, "MDA": 4034, "MCO": 39, "MNG": 3278, "MNE": 628,
    "MAR": 36911, "MOZ": 31255, "MMR": 54410, "NAM": 2541, "NRU": 10,
    "NPL": 29137, "NLD": 17134, "NZL": 4822, "NIC": 6625, "NER": 24207,
    "NGA": 206140, "MKD": 2083, "NOR": 5421, "OMN": 4975, "PAK": 220892,
    "PLW": 18, "PSE": 4803, "PAN": 4315, "PNG": 8947, "PRY": 7133,
    "PER": 32972, "PHL": 109581, "POL": 37847, "PRT": 10196,
    "QAT": 2881, "ROU": 19238, "RUS": 145934, "RWA": 12952,
    "KNA": 53, "LCA": 183, "VCT": 111, "WSM": 198, "SMR": 34,
    "STP": 219, "SAU": 34814, "SEN": 16744, "SRB": 8737, "SYC": 98,
    "SLE": 7977, "SGP": 5850, "SVK": 5460, "SVN": 2079,
    "SLB": 687, "SOM": 15893, "ZAF": 59309, "KOR": 51269,
    "SSD": 11194, "ESP": 46755, "LKA": 21413, "SDN": 43849,
    "SUR": 586, "SWE": 10099, "CHE": 8655, "SYR": 17500,
    "TWN": 23816, "TJK": 9538, "TZA": 59734, "THA": 69800,
    "TLS": 1318, "TGO": 8279, "TON": 104, "TTO": 1399, "TUN": 11819,
    "TUR": 84339, "TKM": 6031, "TUV": 12, "UGA": 45741, "UKR": 43734,
    "ARE": 9890, "GBR": 67886, "USA": 331003, "URY": 3474,
    "UZB": 33469, "VUT": 307, "VEN": 28436, "VNM": 97339,
    "YEM": 29826, "ZMB": 18384, "ZWE": 14863,
}

# ─── Helpers ─────────────────────────────────────────────────────────────────

def fmt_pop(n):
    """Format population number as '2.38B', '500M', '16M' etc."""
    if n >= 1e9:
        return f"{n/1e9:.2f}B"
    elif n >= 1e6:
        return f"{n/1e6:.0f}M"
    else:
        return f"{n/1e3:.0f}K"


def get_iso3(name):
    name = str(name).strip()
    if name in NAME_TO_ISO3:
        return NAME_TO_ISO3[name]
    # Try case-insensitive
    name_lower = name.lower()
    for k, v in NAME_TO_ISO3.items():
        if k.lower() == name_lower:
            return v
    return None


def is_aggregate(name):
    name = str(name).strip()
    if name in REGIONAL_AGGREGATES:
        return True
    # Heuristic: contains commas or slashes often means a group
    for agg in REGIONAL_AGGREGATES:
        if agg.lower() in name.lower():
            return True
    return False


def normalize_pct(val):
    """Parse a percentage value that might be '<1', '%', float, or string."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return 0.0
    s = str(val).strip().replace("%", "").replace(",", ".")
    if s in ("<1", "< 1", "~0", "—", "-", "N/A", "n/a", ""):
        return 0.0
    try:
        f = float(s)
        # Some Pew files store values already as 0-100; some as 0-1
        if f <= 1.0 and f > 0:
            # If ALL values in the file were 0-1, treat as fraction; else percent
            # We'll handle this at file load time
            pass
        return f
    except ValueError:
        return 0.0


def detect_scale(series):
    """Return True if values appear to be 0-1 fractions (not 0-100)."""
    valid = series.dropna().apply(normalize_pct)
    valid = valid[valid > 0]
    if len(valid) == 0:
        return False
    return valid.max() <= 1.5  # if max is ≤ 1.5, assume fraction scale


def load_raw_csv():
    """Load the first CSV found in data/raw/."""
    csv_files = glob.glob(os.path.join(RAW_DIR, "*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {RAW_DIR}. "
            "Please place your Pew Research CSV there."
        )
    path = csv_files[0]
    print(f"Loading: {path}")
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip() for c in df.columns]
    return df


def find_country_col(df):
    """Find the column that contains country names."""
    for candidate in ["Country", "country", "Country Name", "nation",
                      "Nation", "Name", "name"]:
        if candidate in df.columns:
            return candidate
    # Fall back: first string column
    for col in df.columns:
        if df[col].dtype == object:
            return col
    raise ValueError("Cannot identify country name column in CSV.")


def find_religion_cols(df, country_col):
    """Find columns that correspond to religion percentages."""
    religion_map = {}  # col_name → canonical religion
    pop_col = None
    for col in df.columns:
        if col == country_col:
            continue
        col_lower = col.lower().strip()
        # Check for population column
        if any(w in col_lower for w in ["population", "pop ", "pop.", "total pop"]):
            pop_col = col
            continue
        # Check religion aliases
        for alias, canon in RELIGION_ALIASES.items():
            if alias in col_lower:
                religion_map[col] = canon
                break
    return religion_map, pop_col


# ─── Main pipeline ───────────────────────────────────────────────────────────

def build_synthetic_data():
    """
    Build a realistic synthetic dataset when no CSV is found.
    Uses Pew 2020 estimates for major countries.
    """
    print("No CSV found — building from embedded Pew 2020 estimates.")
    rows = [
        # Country, Christianity%, Islam%, Hinduism%, Buddhism%, Judaism%, Folk%, Sikhism%, Other%, Unaffiliated%
        ("Afghanistan",       0,  99.7,   0,    0,    0,    0,    0,    0,   0.3),
        ("Albania",          17,  56.7,   0,    0,    0,    0,    0,    0,  26.3),
        ("Algeria",           1,  99.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("Argentina",        92,   2.0,   0,    0,    0.3,  0,    0,    0,   5.7),
        ("Armenia",          93,   0.5,   0,    0,    0,    0,    0,    0,   6.5),
        ("Australia",        52,   2.6,   1.3,  2.4,  0.4,  0,    0,    0,  38.3),
        ("Austria",          66,   8.0,   0,    0,    0,    0,    0,    0,  26.0),
        ("Azerbaijan",        4,  96.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("Bahrain",           9,  73.7,  10,    0,    0,    0,    0,    0,   7.3),
        ("Bangladesh",        8,  90.4,   1,    0.6,  0,    0,    0,    0,   0  ),
        ("Belarus",          72,   1.0,   0,    0,    0,    0,    0,    0,  27.0),
        ("Belgium",          57,   5.0,   0,    0,    0.3,  0,    0,    0,  37.7),
        ("Bolivia",          95,   0.1,   0,    0,    0,    3.0,  0,    0,   1.9),
        ("Bosnia and Herzegovina", 35, 51, 0,   0,    0,    0,    0,    0,  14.0),
        ("Brazil",           88,   0.4,   0,    0,    0,    2.0,  0,    0,   8  ),
        ("Bulgaria",         68,  10.0,   0,    0,    0,    0,    0,    0,  22.0),
        ("Burundi",          93,   5.0,   0,    0,    0,    1.0,  0,    0,   1.0),
        ("Cambodia",          2,   2.0,   0,   97.0,  0,    0,    0,    0,   0.5),
        ("Cameroon",         69,  21.0,   0,    0,    0,    8.0,  0,    0,   2.0),
        ("Canada",           63,   3.2,   1.5,  1.1,  1.0,  0,    0.5,  0,  28.7),
        ("Chad",             35,  58.4,   0,    0,    0,    4.5,  0,    0,   2.1),
        ("Chile",            89,   0.2,   0,    0,    0.1,  0,    0,    0,  10.7),
        ("China",             5,   1.8,   0,   18.0,  0,   21.9,  0,    2,  51.8),
        ("Colombia",         95,   0.1,   0,    0,    0,    0.1,  0,    0,   4.8),
        ("Congo DR",         96,   1.5,   0,    0,    0,    1.0,  0,    0,   1.5),
        ("Congo",            86,   1.6,   0,    0,    0,   10.0,  0,    0,   2.4),
        ("Cote d'Ivoire",    36,  42.9,   0,    0,    0,   17.0,  0,    0,   4.1),
        ("Croatia",          86,   1.5,   0,    0,    0,    0,    0,    0,  12.5),
        ("Cuba",             54,   0.1,   0,    0,    0,   17.0,  0,    0,  23.0),
        ("Czech Republic",   22,   0.1,   0,    0,    0,    0,    0,    0,  77.0),
        ("Denmark",          74,   5.0,   0,    0,    0,    0,    0,    0,  18.0),
        ("Dominican Republic", 91, 0.2,   0,    0,    0,    2.0,  0,    0,   6.8),
        ("Ecuador",          94,   0.1,   0,    0,    0,    0,    0,    0,   5.9),
        ("Egypt",             9,  91.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("El Salvador",      91,   0.2,   0,    0,    0,    0,    0,    0,   8.8),
        ("Ethiopia",         63,  34.1,   0,    0,    0,    2.6,  0,    0,   0.3),
        ("Finland",          69,   1.8,   0,    0,    0,    0,    0,    0,  29.2),
        ("France",           47,  8.8,   1.0,  0.5,   0.7,  0,    0,    0,  39.0),
        ("Georgia",          87,  10.7,   0,    0,    0,    0,    0,    0,   2.3),
        ("Germany",          53,   6.1,   0.3,  0.2,  0.2,  0,    0,    0,  36.2),
        ("Ghana",            71,  17.6,   0,    0,    0,   10.0,  0,    0,   1.4),
        ("Greece",           90,   4.3,   0,    0,    0,    0,    0,    0,   5.7),
        ("Guatemala",        96,   0.1,   0,    0,    0,    1.0,  0,    0,   2.9),
        ("Guinea",            5,  84.4,   0,    0,    0,   10.0,  0,    0,   0.6),
        ("Haiti",            87,   0.1,   0,    0,    0,   11.0,  0,    0,   1.9),
        ("Honduras",         97,   0.1,   0,    0,    0,    0.1,  0,    0,   2.8),
        ("Hungary",          70,   0.3,   0,    0,    0,    0,    0,    0,  27.7),
        ("India",            2.3,  14.2, 79.8,  0.8,  0.4,   0,   1.7,  0,   0.6),
        ("Indonesia",        10,  87.2,   1.7,  0.7,  0,    1.8,  0,    0,   0.2),
        ("Iran",              1,  99.4,   0,    0,    0,    0,    0,    0,   0.6),
        ("Iraq",              1,  98.9,   0,    0,    0,    0,    0,    0,   0.1),
        ("Ireland",          86,   1.3,   1.0,  0.5,  0.1,  0,    0,    0,  11.1),
        ("Israel",           1.9,  17.7,  0,    0,   74.7,  0,    0,    0,   5.7),
        ("Italy",            73,   4.8,   0.3,  0.2,  0.1,  0,    0,    0,  21.6),
        ("Japan",             1,   0.2,   0,   36.2,  0,   51.8,  0,    0,   7),
        ("Jordan",            2,  97.2,   0,    0,    0,    0,    0,    0,   0.8),
        ("Kazakhstan",        5,  70.2,   0,    0.1,  0,    0,    0,    0,  24.7),
        ("Kenya",            85,   11.0,  0.4,  0,    0,    2.0,  0,    0,   1.6),
        ("Kuwait",            4,  74.1,  18.0,  0,    0,    0,    0,    0,   3.9),
        ("Kyrgyzstan",        7,  88.0,   0,    0.2,  0,    0,    0,    0,   4.8),
        ("Laos",              2,   0.5,   0,   64.7,  0,   33.0,  0,    0,   0.3),
        ("Lebanon",          36,  61.3,   0,    0,    0,    0,    0,    0,   2.7),
        ("Liberia",          86,  12.2,   0,    0,    0,    1.5,  0,    0,   0.3),
        ("Libya",             1,  96.6,   0,    0,    0,    0,    0,    0,   3.4),
        ("Madagascar",       85,   7.0,   0,    0,    0,    6.0,  0,    0,   2  ),
        ("Malawi",           83,  13.8,   0,    0,    0,    1.5,  0,    0,   1.7),
        ("Malaysia",          9,  61.3,   6.3,  19.8,  0,   1.3,  0,    0,   0.8),
        ("Mali",             2,  94.8,   0,    0,    0,    2.4,  0,    0,   0.8),
        ("Mauritania",        1,  99.9,   0,    0,    0,    0,    0,    0,   0.1),
        ("Mexico",           90,   0.3,   0,    0,    0,    0.3,  0,    0,   9.4),
        ("Mongolia",          2,   3.0,   0,   53.0,  0,   38.6,  0,    0,   2),
        ("Morocco",           1,  99.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("Mozambique",       57,  18.9,   0,    0,    0,   19.0,  0,    0,   5.1),
        ("Myanmar",          4,   4.3,   1.0,  87.9,  0,    2.5,  0,    0,   0.3),
        ("Namibia",          96,   0.1,   0,    0,    0,    2.0,  0,    0,   1.9),
        ("Nepal",            1.4,  4.4,  81.3,  9.0,  0,    3.0,  0.4,  0,   0.5),
        ("Netherlands",      43,   5.0,   1.1,  0.6,  0.2,  0,    0,    0,  50.1),
        ("New Zealand",      48,   1.3,   2.1,  1.5,  0.2,  0,    0,    0,  48.9),
        ("Nicaragua",        87,   0.1,   0,    0,    0,    0.1,  0,    0,  12.8),
        ("Niger",             1,  98.3,   0,    0,    0,    0.4,  0,    0,   0.3),
        ("Nigeria",          49,  48.8,   0,    0,    0,    1.0,  0,    0,   1.2),
        ("North Korea",       2,   0.1,   0,   22.9,  0,   72.0,  0,    0,   3  ),
        ("Norway",           72,   3.4,   0.5,  0.5,  0.1,  0,    0,    0,  23.5),
        ("Oman",              0,  85.9,   5.5,  0,    0,    0,    0.4,  0,   8.2),
        ("Pakistan",          1,  96.5,   1.6,  0.2,  0,    0,    0.5,  0,   0.2),
        ("Panama",           90,   1.8,   0.5,  0,    0.1,  0,    0,    0,   7.6),
        ("Papua New Guinea", 98,   0.1,   0,    0,    0,    1.0,  0,    0,   0.9),
        ("Paraguay",         96,   0.5,   0,    0,    0,    0,    0,    0,   3.5),
        ("Peru",             95,   0.1,   0,    0,    0,    0.5,  0,    0,   4.4),
        ("Philippines",      91,   6.0,   0,    0,    0,    0.1,  0,    0,   0.1),  # corrected
        ("Poland",           91,   0.1,   0,    0,    0,    0,    0,    0,   8.9),
        ("Portugal",         86,   0.4,   0,    0,    0,    0,    0,    0,  13.6),
        ("Qatar",             9,  65.5,  15.9,  0,    0,    0,    0.7,  0,   8.9),
        ("Romania",          92,   0.3,   0,    0,    0,    0,    0,    0,   7.7),
        ("Russia",           71,   6.5,   0,    0,    0,    0,    0,    0,  22.5),
        ("Rwanda",           93,   2.0,   0,    0,    0,    3.0,  0,    0,   2  ),
        ("Saudi Arabia",      3,  97.1,   0,    0,    0,    0,    0,    0,   0  ),  # ~3% expat Christian
        ("Senegal",           4,  95.9,   0,    0,    0,    0,    0,    0,   0.1),
        ("Serbia",           91,   3.1,   0,    0,    0,    0,    0,    0,   5.9),
        ("Sierra Leone",     24,  78.0,   0,    0,    0,    6.0,  0,    0,   2  ),
        ("Singapore",        19,  15.6,   5.0,  33.9,  0,    1.0,  0,    0,  18.5),
        ("Slovakia",         74,   0.2,   0,    0,    0,    0,    0,    0,  25.8),
        ("Somalia",           0,  99.8,   0,    0,    0,    0,    0,    0,   0.2),
        ("South Africa",     86,   1.9,   1.3,  0.2,  0.2,  3.0,  0,    0,   7.4),
        ("South Korea",      29,   0.5,   0,   23.0,  0,    0.9,  0,    0,  46.6),
        ("South Sudan",      61,  35.6,   0,    0,    0,    2.0,  0,    0,   1.4),
        ("Spain",            67,   2.6,   0.4,  0.2,  0.1,  0,    0,    0,  29.7),
        ("Sri Lanka",         7,  9.7,   12.6,  70.2,  0,    0,    0,    0,   0.5),
        ("Sudan",             3,  97.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("Sweden",           64,   8.1,   0.3,  0.2,  0.2,  0,    0,    0,  27.2),
        ("Switzerland",      62,   5.4,   0.5,  0.4,  0.3,  0,    0,    0,  31.4),
        ("Syria",             5,  92.8,   0,    0,    0,    0,    0,    0,   2.2),
        ("Taiwan",            4,   0.3,   0,   35.1,  0,   44.0,  0,    0,  14.7),
        ("Tajikistan",        1,  98.0,   0,    0,    0,    0,    0,    0,   1  ),
        ("Tanzania",         61,  35.2,   0,    0,    0,    2.0,  0,    0,   1.8),
        ("Thailand",          1,   4.9,   0.1,  93.2,  0,    0.6,  0,    0,   0.2),
        ("Togo",             43,  14.0,   0,    0,    0,   41.0,  0,    0,   2  ),
        ("Trinidad and Tobago", 65, 5.9, 18.2,  0.9,  0.2,  0,    0,    0,   9.8),
        ("Tunisia",           0,  99.8,   0,    0,    0,    0,    0,    0,   0.2),
        ("Turkey",            2,  98.0,   0,    0,    0,    0,    0,    0,   0  ),
        ("Turkmenistan",      0,  93.0,   0,    0,    0,    0,    0,    0,   7  ),
        ("Uganda",           86,  13.7,   0,    0,    0,    0.1,  0,    0,   0.2),
        ("Ukraine",          87,   1.1,   0,    0,    0,    0,    0,    0,  11.9),
        ("United Arab Emirates", 12, 76.9, 6.6,  0,   0,    0,    0.7,  0,   3.8),
        ("United Kingdom",   53,   5.0,   1.3,  0.4,  0.5,  0,    0.2,  0,  37.6),
        ("United States",    65,   1.1,   1.0,  0.7,  1.9,  0,    0,    0,  26  ),
        ("Uruguay",          42,   0.5,   0,    0,    0,    0,    0,    0,  57.5),
        ("Uzbekistan",        1,  88.0,   0,    0,    0,    0,    0,    0,  11  ),
        ("Venezuela",        95,   0.3,   0,    0,    0,    0.5,  0,    0,   4.2),
        ("Vietnam",           7,   0.1,   0,   14.9,  0,   45.3,  0,    0,  29.6),
        ("Yemen",             1,  99.2,   0,    0,    0,    0,    0,    0,   0.8),
        ("Zambia",           95,   1.0,   0,    0,    0,    2.0,  0,    0,   2  ),
        ("Zimbabwe",         87,   1.0,   0,    0,    0,    9.0,  0,    0,   3  ),
    ]

    cols = ["Country", "Christianity", "Islam", "Hinduism", "Buddhism",
            "Judaism", "Folk", "Sikhism", "Other", "Unaffiliated"]
    df = pd.DataFrame(rows, columns=cols)
    return df, None  # no population column


def process(df, religion_map, pop_col):
    """Process the dataframe and return list of country dicts."""
    country_col = find_country_col(df)
    results = []

    for _, row in df.iterrows():
        name = str(row[country_col]).strip()
        if not name or name.lower() in ("nan", ""):
            continue
        if is_aggregate(name):
            continue

        iso3 = get_iso3(name)
        if iso3 is None:
            print(f"  Warning: Cannot map '{name}' to ISO3, skipping.")
            continue

        # Collect religion percentages
        breakdown_raw = {}
        for col, canon in religion_map.items():
            pct = normalize_pct(row.get(col, 0))
            if canon in breakdown_raw:
                breakdown_raw[canon] = max(breakdown_raw[canon], pct)
            else:
                breakdown_raw[canon] = pct

        # Detect scale (fraction 0-1 vs percentage 0-100)
        vals = [v for v in breakdown_raw.values() if v > 0]
        if vals and max(vals) <= 1.5:
            breakdown_raw = {k: v * 100 for k, v in breakdown_raw.items()}

        # Normalise to sum ≤ 100 (handle rounding)
        total = sum(breakdown_raw.values())
        if total > 105:
            breakdown_raw = {k: v / total * 100 for k, v in breakdown_raw.items()}

        # Population
        if pop_col and not pd.isna(row.get(pop_col, float("nan"))):
            pop_raw = str(row[pop_col]).replace(",", "").replace(" ", "")
            try:
                pop = int(float(pop_raw))
                if pop < 1000:
                    pop = pop * 1000  # might be in thousands
            except ValueError:
                pop = UN_POP_2020.get(iso3, 0) * 1000
        else:
            pop = UN_POP_2020.get(iso3, 0) * 1000

        # Build breakdown list (only >= 1%)
        breakdown = []
        for rel in RELIGION_ORDER:
            pct = breakdown_raw.get(rel, 0.0)
            if pct >= 1.0:
                breakdown.append({
                    "religion": rel,
                    "pct": round(pct, 1),
                    "population": int(pop * pct / 100),
                })

        if not breakdown:
            continue

        # Dominant religion
        dominant_entry = max(breakdown, key=lambda x: x["pct"])
        dominant = dominant_entry["religion"]
        dominant_pct = dominant_entry["pct"]
        contested = dominant_pct < 55.0

        # Tier
        if iso3 in LARGE_COUNTRIES:
            tier = "large"
        elif iso3 in SMALL_COUNTRIES:
            tier = "small"
        else:
            tier = "medium"

        region = COUNTRY_REGION.get(iso3, "Other")

        results.append({
            "name": name,
            "iso3": iso3,
            "tier": tier,
            "dominant": dominant,
            "dominantPct": dominant_pct,
            "contested": contested,
            "region": region,
            "population": pop,
            "breakdown": breakdown,
        })

    return results


def build_global_totals(countries, religion_colors):
    """Aggregate all country breakdowns into global religion totals."""
    totals = {}
    country_counts = {}
    for c in countries:
        for b in c["breakdown"]:
            rel = b["religion"]
            if rel not in totals:
                totals[rel] = 0
                country_counts[rel] = 0
            totals[rel] += b["population"]
            country_counts[rel] += 1

    world_pop = sum(c["population"] for c in countries)

    result = []
    for rel in RELIGION_ORDER:
        if rel not in totals:
            continue
        pop = totals[rel]
        pct = round(pop / world_pop * 100, 1) if world_pop else 0
        result.append({
            "religion": rel,
            "population": pop,
            "percentage": pct,
            "color": religion_colors[rel]["color"],
            "borderColor": religion_colors[rel]["borderColor"],
            "countries": country_counts[rel],
        })

    result.sort(key=lambda x: x["population"], reverse=True)
    return result


def build_regions(countries):
    """Aggregate countries into regional summaries."""
    region_data = {}
    for c in countries:
        reg = c["region"]
        if reg not in region_data:
            region_data[reg] = {"countries": 0, "population": 0, "breakdown_raw": {}}
        region_data[reg]["countries"] += 1
        region_data[reg]["population"] += c["population"]
        for b in c["breakdown"]:
            rel = b["religion"]
            if rel not in region_data[reg]["breakdown_raw"]:
                region_data[reg]["breakdown_raw"][rel] = 0
            region_data[reg]["breakdown_raw"][rel] += b["population"]

    result = []
    for reg, d in region_data.items():
        total = d["population"]
        breakdown = []
        for rel in RELIGION_ORDER:
            pop = d["breakdown_raw"].get(rel, 0)
            if pop == 0:
                continue
            pct = round(pop / total * 100, 1) if total else 0
            breakdown.append({"religion": rel, "pct": pct, "population": pop})
        breakdown.sort(key=lambda x: x["population"], reverse=True)
        result.append({
            "region": reg,
            "countries": d["countries"],
            "population": total,
            "breakdown": breakdown,
        })

    result.sort(key=lambda x: x["population"], reverse=True)
    return result


def main():
    # Religion colors (mirrors religions.js)
    RELIGION_COLORS = {
        "Christianity": {"color": "#F5F5F0", "borderColor": "#C8C8C0"},
        "Islam":        {"color": "#2D7D46", "borderColor": "#1A5C30"},
        "Hinduism":     {"color": "#E8780A", "borderColor": "#C05E00"},
        "Buddhism":     {"color": "#C8960C", "borderColor": "#A07000"},
        "Judaism":      {"color": "#2954A3", "borderColor": "#1A3A80"},
        "Folk":         {"color": "#A0522D", "borderColor": "#7A3A1A"},
        "Sikhism":      {"color": "#1A7A6E", "borderColor": "#0F5A50"},
        "Other":        {"color": "#7B5EA7", "borderColor": "#5A3A80"},
        "Unaffiliated": {"color": "#9E9E9E", "borderColor": "#707070"},
    }

    # Try to load CSV; fall back to synthetic data
    try:
        df = load_raw_csv()
        country_col = find_country_col(df)
        religion_map, pop_col = find_religion_cols(df, country_col)
        if not religion_map:
            print("  Warning: No religion columns detected in CSV, using synthetic data.")
            df, pop_col = build_synthetic_data()
            religion_map = {r: r for r in RELIGION_ORDER if r in df.columns}
    except FileNotFoundError as e:
        print(e)
        df, pop_col = build_synthetic_data()
        religion_map = {r: r for r in RELIGION_ORDER if r in df.columns}

    countries = process(df, religion_map, pop_col)
    print(f"  Processed {len(countries)} countries.")

    countries_dict = {c["iso3"]: c for c in countries}

    global_totals = build_global_totals(countries, RELIGION_COLORS)
    regions = build_regions(countries)

    # Write outputs
    with open(os.path.join(OUT_DIR, "countries.json"), "w") as f:
        json.dump(countries_dict, f, indent=2)
    print(f"  Wrote countries.json ({len(countries_dict)} entries)")

    with open(os.path.join(OUT_DIR, "global_totals.json"), "w") as f:
        json.dump(global_totals, f, indent=2)
    print(f"  Wrote global_totals.json ({len(global_totals)} religions)")

    with open(os.path.join(OUT_DIR, "regions.json"), "w") as f:
        json.dump(regions, f, indent=2)
    print(f"  Wrote regions.json ({len(regions)} regions)")

    # Copy to static/
    for fname in ["countries.json", "global_totals.json", "regions.json"]:
        src = os.path.join(OUT_DIR, fname)
        dst = os.path.join(STATIC_DIR, fname)
        with open(src) as fi, open(dst, "w") as fo:
            fo.write(fi.read())
    print("  Copied JSON files to static/")


if __name__ == "__main__":
    main()
