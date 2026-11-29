import re
import sys
import unicodedata

import requests
from bs4 import BeautifulSoup


URL = "https://www.postesrpske.com/spisak-zemalja-medjunarodne-posiljke/"
OUTPUT_FILE = "output_srpske.txt"

# Safety limits: never overwrite the output file if the page
# structure looks broken.
MIN_ROWS = 100
MIN_AVAILABLE = 50


# ---------------------------------------------------------------
# Master list of 248 Postcrossing numbers
# ---------------------------------------------------------------
POSTCROSSING = {
    1: "Afghanistan", 2: "Åland Islands", 3: "Albania", 4: "Algeria",
    5: "American Samoa", 6: "Andorra", 7: "Angola", 8: "Anguilla",
    9: "Antarctica", 10: "Antigua and Barbuda", 11: "Argentina",
    12: "Armenia", 13: "Aruba", 14: "Australia", 15: "Austria",
    16: "Azerbaijan", 17: "Bahamas", 18: "Bahrain", 19: "Bangladesh",
    20: "Barbados", 21: "Belarus", 22: "Belgium", 23: "Belize",
    24: "Benin", 25: "Bermuda", 26: "Bhutan", 27: "Bolivia",
    28: "Bonaire, Sint Eustatius and Saba", 29: "Bosnia-Herzegovina",
    30: "Botswana", 31: "Brazil", 32: "British Indian Ocean Territory",
    33: "Brunei", 34: "Bulgaria", 35: "Burkina Faso", 36: "Burundi",
    37: "Cabo Verde", 38: "Cambodia", 39: "Cameroon", 40: "Canada",
    41: "Cayman Islands", 42: "Central African Republic", 43: "Chad",
    44: "Chile", 45: "China", 46: "Christmas Island",
    47: "Cocos Islands", 48: "Colombia", 49: "Comoros", 50: "Congo",
    51: "Congo (Dem. Rep.)", 52: "Cook Islands", 53: "Costa Rica",
    54: "Côte d'Ivoire", 55: "Croatia", 56: "Cuba", 57: "Curaçao",
    58: "Cyprus", 59: "Czech Republic", 60: "Denmark", 61: "Djibouti",
    62: "Dominica", 63: "Dominican Republic", 64: "Ecuador",
    65: "Egypt", 66: "El Salvador", 67: "Equatorial Guinea",
    68: "Eritrea", 69: "Estonia", 70: "Eswatini", 71: "Ethiopia",
    72: "Falkland Islands (Malvinas)", 73: "Faroe Islands", 74: "Fiji",
    75: "Finland", 76: "France", 77: "French Guiana",
    78: "French Polynesia", 79: "French Southern Territories",
    80: "Gabon", 81: "Gambia", 82: "Georgia", 83: "Germany",
    84: "Ghana", 85: "Gibraltar", 86: "Greece", 87: "Greenland",
    88: "Grenada", 89: "Guadeloupe", 90: "Guam", 91: "Guatemala",
    92: "Guernsey", 93: "Guinea", 94: "Guinea-Bissau", 95: "Guyana",
    96: "Haiti", 97: "Honduras", 98: "Hong Kong", 99: "Hungary",
    100: "Iceland", 101: "India", 102: "Indonesia", 103: "Iran",
    104: "Iraq", 105: "Ireland", 106: "Isle of Man", 107: "Israel",
    108: "Italy", 109: "Jamaica", 110: "Japan", 111: "Jersey",
    112: "Jordan", 113: "Kazakhstan", 114: "Kenya", 115: "Kiribati",
    116: "Korea (North)", 117: "Korea (South)", 118: "Kosovo",
    119: "Kuwait", 120: "Kyrgyzstan", 121: "Laos", 122: "Latvia",
    123: "Lebanon", 124: "Lesotho", 125: "Liberia", 126: "Libya",
    127: "Liechtenstein", 128: "Lithuania", 129: "Luxembourg",
    130: "Macao", 131: "Madagascar", 132: "Malawi", 133: "Malaysia",
    134: "Maldives", 135: "Mali", 136: "Malta",
    137: "Marshall Islands", 138: "Martinique", 139: "Mauritania",
    140: "Mauritius", 141: "Mayotte", 142: "Mexico",
    143: "Micronesia", 144: "Moldova", 145: "Monaco", 146: "Mongolia",
    147: "Montenegro", 148: "Montserrat", 149: "Morocco",
    150: "Mozambique", 151: "Myanmar", 152: "Namibia",
    153: "Naoero (Nauru)", 154: "Nepal", 155: "Netherlands",
    156: "New Caledonia", 157: "New Zealand", 158: "Nicaragua",
    159: "Niger", 160: "Nigeria", 161: "Niue", 162: "Norfolk Island",
    163: "Northern Mariana Islands", 164: "North Macedonia",
    165: "Norway", 166: "Oman", 167: "Pakistan", 168: "Palau",
    169: "Palestine", 170: "Panama", 171: "Papua New Guinea",
    172: "Paraguay", 173: "Peru", 174: "Philippines", 175: "Pitcairn",
    176: "Poland", 177: "Portugal", 178: "Puerto Rico", 179: "Qatar",
    180: "Réunion", 181: "Romania", 182: "Russia", 183: "Rwanda",
    184: "Saint Barthélemy",
    185: "Saint Helena, Ascension and Tristan da Cunha",
    186: "Saint Kitts and Nevis", 187: "Saint Lucia",
    188: "Saint Martin", 189: "Saint Pierre & Miquelon",
    190: "Saint Vincent and the Grenadines", 191: "Samoa",
    192: "San Marino", 193: "Sao Tome and Principe",
    194: "Saudi Arabia", 195: "Senegal", 196: "Serbia",
    197: "Seychelles", 198: "Sierra Leone", 199: "Singapore",
    200: "Sint Maarten", 201: "Slovakia", 202: "Slovenia",
    203: "Solomon Islands", 204: "Somalia", 205: "South Africa",
    206: "South Georgia and S. Sandwich Islands", 207: "South Sudan",
    208: "Spain", 209: "Sri Lanka", 210: "Sudan", 211: "Suriname",
    212: "Svalbard and Jan Mayen", 213: "Sweden", 214: "Switzerland",
    215: "Syria", 216: "Taiwan", 217: "Tajikistan", 218: "Tanzania",
    219: "Thailand", 220: "Timor-Leste", 221: "Togo", 222: "Tokelau",
    223: "Tonga", 224: "Trinidad and Tobago", 225: "Tunisia",
    226: "Türkiye", 227: "Turkmenistan",
    228: "Turks and Caicos Islands", 229: "Tuvalu", 230: "Uganda",
    231: "Ukraine", 232: "United Arab Emirates",
    233: "United Kingdom", 234: "Uruguay", 235: "U.S.A.",
    236: "U.S. Minor Outlying Islands", 237: "Uzbekistan",
    238: "Vanuatu", 239: "Vatican", 240: "Venezuela", 241: "Vietnam",
    242: "Virgin Islands (British)", 243: "Virgin Islands of the USA",
    244: "Wallis & Futuna", 245: "Western Sahara", 246: "Yemen",
    247: "Zambia", 248: "Zimbabwe",
}


# ---------------------------------------------------------------
# Two-letter code -> Postcrossing number (fallback matching)
# ---------------------------------------------------------------
CODE_TO_NUMBER = {
    "AF": 1, "AX": 2, "AL": 3, "DZ": 4, "AS": 5, "AD": 6, "AO": 7,
    "AI": 8, "AQ": 9, "AG": 10, "AR": 11, "AM": 12, "AW": 13,
    "AU": 14, "AT": 15, "AZ": 16, "BS": 17, "BH": 18, "BD": 19,
    "BB": 20, "BY": 21, "BE": 22, "BZ": 23, "BJ": 24, "BM": 25,
    "BT": 26, "BO": 27, "BQ": 28, "BA": 29, "BW": 30, "BR": 31,
    "IO": 32, "BN": 33, "BG": 34, "BF": 35, "BI": 36, "CV": 37,
    "KH": 38, "CM": 39, "CA": 40, "KY": 41, "CF": 42, "TD": 43,
    "CL": 44, "CN": 45, "CX": 46, "CC": 47, "CO": 48, "KM": 49,
    "CG": 50, "CD": 51, "CK": 52, "CR": 53, "CI": 54, "HR": 55,
    "CU": 56, "CW": 57, "CY": 58, "CZ": 59, "DK": 60, "DJ": 61,
    "DM": 62, "DO": 63, "EC": 64, "EG": 65, "SV": 66, "GQ": 67,
    "ER": 68, "EE": 69, "SZ": 70, "ET": 71, "FK": 72, "FO": 73,
    "FJ": 74, "FI": 75, "FR": 76, "GF": 77, "PF": 78, "TF": 79,
    "GA": 80, "GM": 81, "GE": 82, "DE": 83, "GH": 84, "GI": 85,
    "GR": 86, "GL": 87, "GD": 88, "GP": 89, "GU": 90, "GT": 91,
    "GG": 92, "GN": 93, "GW": 94, "GY": 95, "HT": 96, "HN": 97,
    "HK": 98, "HU": 99, "IS": 100, "IN": 101, "ID": 102, "IR": 103,
    "IQ": 104, "IE": 105, "IM": 106, "IL": 107, "IT": 108,
    "JM": 109, "JP": 110, "JE": 111, "JO": 112, "KZ": 113,
    "KE": 114, "KI": 115, "KP": 116, "KR": 117, "XK": 118,
    "KW": 119, "KG": 120, "LA": 121, "LV": 122, "LB": 123,
    "LS": 124, "LR": 125, "LY": 126, "LI": 127, "LT": 128,
    "LU": 129, "MO": 130, "MG": 131, "MW": 132, "MY": 133,
    "MV": 134, "ML": 135, "MT": 136, "MH": 137, "MQ": 138,
    "MR": 139, "MU": 140, "YT": 141, "MX": 142, "FM": 143,
    "MD": 144, "MC": 145, "MN": 146, "ME": 147, "MS": 148,
    "MA": 149, "MZ": 150, "MM": 151, "NA": 152, "NR": 153,
    "NP": 154, "NL": 155, "NC": 156, "NZ": 157, "NI": 158,
    "NE": 159, "NG": 160, "NU": 161, "NF": 162, "MP": 163,
    "MK": 164, "NO": 165, "OM": 166, "PK": 167, "PW": 168,
    "PS": 169, "PA": 170, "PG": 171, "PY": 172, "PE": 173,
    "PH": 174, "PN": 175, "PL": 176, "PT": 177, "PR": 178,
    "QA": 179, "RE": 180, "RO": 181, "RU": 182, "RW": 183,
    "BL": 184, "SH": 185, "AC": 185, "TA": 185, "KN": 186,
    "LC": 187, "MF": 188, "PM": 189, "VC": 190, "WS": 191,
    "SM": 192, "ST": 193, "SA": 194, "SN": 195, "RS": 196,
    "SC": 197, "SL": 198, "SG": 199, "SX": 200, "SK": 201,
    "SI": 202, "SB": 203, "SO": 204, "ZA": 205, "GS": 206,
    "SS": 207, "ES": 208, "LK": 209, "SD": 210, "SR": 211,
    "SJ": 212, "SE": 213, "CH": 214, "SY": 215, "TW": 216,
    "TJ": 217, "TZ": 218, "TH": 219, "TL": 220, "TG": 221,
    "TK": 222, "TO": 223, "TT": 224, "TN": 225, "TR": 226,
    "TM": 227, "TC": 228, "TV": 229, "UG": 230, "UA": 231,
    "AE": 232, "GB": 233, "UY": 234, "US": 235, "UM": 236,
    "UZ": 237, "VU": 238, "VA": 239, "VE": 240, "VN": 241,
    "VG": 242, "VI": 243, "WF": 244, "EH": 245, "YE": 246,
    "ZM": 247, "ZW": 248,
}


# ---------------------------------------------------------------
# Destinations to ignore completely
# ---------------------------------------------------------------
IGNORE_PHRASES = [
    "azori", "azores", "acores",
    "bouvet", "bovet",
    "canary", "kanarska", "kanarska ostrva",
    "channel islands",
    "heard", "mcdonald",
    "italijanske poste",
    "madeira",
    "ria",
]


# ---------------------------------------------------------------
# Name rules, checked BEFORE the code.
# Needed because the Srpske page uses (GB) for Guernsey, Jersey
# and Isle of Man, and non-standard codes for Ascension (AC) and
# Tristan da Cunha (TA). Order matters: first match wins.
# ---------------------------------------------------------------
NAME_RULES = [
    (92, ["guernsey", "gernzi"]),
    (111, ["jersey", "dzersi"]),
    (106, ["isle of man", "man"]),
    (185, ["helena", "ascension", "tristan"]),
    (10, ["antigua", "antigva", "barbuda"]),
    (28, ["bonaire", "eustatius", "saba"]),
    (186, ["kitts", "nevis", "kristofer", "christopher"]),
    (204, ["somaliland", "somalia", "somalija"]),
    (224, ["trinidad", "tobago"]),
    (190, ["vincent"]),
    (66, ["salvador"]),
    (70, ["swaziland", "svaziland", "eswatini"]),
    (37, ["cape verde", "cabo verde"]),
    (54, ["ivoire", "ivoir", "ivory coast"]),
    (51, ["zaire", "kinshasa", "democratic republic of the congo"]),
    (50, ["brazzaville", "republic of the congo"]),
    (78, ["tahiti"]),
    (116, ["korea democrat", "north korea",
           "dem people s rep of korea", "dem peoples rep of korea"]),
    (117, ["korea rep", "korea republic", "south korea"]),
    (164, ["macedonia"]),
    (153, ["nauru", "naoero"]),
    (191, ["western samoa"]),
    (220, ["east timor", "timor leste"]),
    (226, ["turkey", "turkiye"]),
    (232, ["dubai"]),
    (242, ["british virgin", "virgin islands uk",
           "virgin islands british"]),
    (243, ["virgin"]),
    (233, ["great britain", "england", "united kingdom"]),
    (239, ["holy see", "vatican"]),
    (59, ["czechia"]),
]


# ---------------------------------------------------------------
# Combined destinations: if any part is suspended, the whole
# Postcrossing destination is suspended.
# ---------------------------------------------------------------
GROUPS = {
    185: [
        ("Saint Helena", ["helena"]),
        ("Ascension", ["ascension"]),
        ("Tristan da Cunha", ["tristan"]),
    ],
    10: [
        ("Antigua", ["antigua", "antigva"]),
        ("Barbuda", ["barbuda"]),
    ],
    28: [
        ("Bonaire", ["bonaire"]),
        ("Sint Eustatius", ["eustatius"]),
        ("Saba", ["saba"]),
    ],
    186: [
        ("Saint Kitts", ["kitts", "kristofer", "christopher"]),
        ("Nevis", ["nevis"]),
    ],
    204: [
        ("Somalia", ["somalia", "somalija"]),
        ("Somaliland", ["somaliland"]),
    ],
    224: [
        ("Trinidad", ["trinidad"]),
        ("Tobago", ["tobago"]),
    ],
}


CODE_RE = re.compile(r"\(([A-Za-z]{2})\)")

STATUS_OK = "OK"
STATUS_STOP = "STOP"
STATUS_NO_LETTER = "NO_LETTER"

TAG_STOP = "(STOP)"
TAG_NO_LETTER = "(Pismonosne not available)"


def normalize_text(text):
    text = unicodedata.normalize("NFD", text)
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = text.lower()
    text = text.replace("đ", "dj").replace("ð", "dj")
    text = text.replace("&", " and ")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def has_phrase(normalized, phrase):
    return f" {phrase} " in f" {normalized} "


def clean_cell_text(text):
    text = text.replace("*", "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def get_status(services_text):
    words = set(normalize_text(services_text).split())
    if "stop" in words:
        return STATUS_STOP
    if "pismonosne" in words:
        return STATUS_OK
    # Cannot confirm Pismonosne -> treat as suspended.
    return STATUS_NO_LETTER


def resolve_number(name_text):
    """Return a Postcrossing number, 'IGNORE', or None."""
    normalized = normalize_text(name_text)

    for phrase in IGNORE_PHRASES:
        if has_phrase(normalized, phrase):
            return "IGNORE"

    for number, phrases in NAME_RULES:
        for phrase in phrases:
            if has_phrase(normalized, phrase):
                return number

    match = CODE_RE.search(name_text)
