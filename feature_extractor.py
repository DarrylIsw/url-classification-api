# =========================================================
# feature_extractor.py
# FIXED DEPLOYMENT FEATURE EXTRACTION PIPELINE
# =========================================================

import re
import numpy as np
import tldextract

from urllib.parse import urlparse

# =========================================================
# SUSPICIOUS KEYWORDS
# =========================================================

SUSPICIOUS_KEYWORDS = [
    "login",
    "verify",
    "secure",
    "account",
    "update",
    "bank",
    "signin",
    "payment",
    "confirm",
    "free",
    "bonus",
    "win",
    "casino",
    "porn",
    "adult",
    "sex",
    "xxx",
    "hack",
    "crack",
    "torrent",
    "pirate"
]

# =========================================================
# BRAND KEYWORDS
# =========================================================

BRAND_KEYWORDS = [
    "paypal",
    "google",
    "facebook",
    "instagram",
    "microsoft",
    "apple",
    "amazon",
    "netflix",
    "bank",
    "whatsapp"
]

# =========================================================
# URL SHORTENERS
# =========================================================

SHORTENING_SERVICES = [
    "bit.ly",
    "goo.gl",
    "tinyurl.com",
    "ow.ly",
    "t.co",
    "is.gd",
    "buff.ly",
    "adf.ly",
    "tiny.cc",
    "shorturl.at"
]

# =========================================================
# HIGH RISK TLDS
# =========================================================

HIGH_RISK_TLDS = [
    "tk",
    "ml",
    "ga",
    "cf",
    "gq",
    "xyz",
    "top",
    "work",
    "support",
    "click",
    "country",
    "stream",
    "download"
]

# =========================================================
# HELPERS
# =========================================================

def normalize_url(url):

    url = str(url).strip().lower()

    if not re.match(r'^[a-zA-Z]+://', url):
        url = "http://" + url

    return url

# =========================================================

def calculate_entropy(text):

    text = str(text)

    prob = [
        float(text.count(c)) / len(text)
        for c in dict.fromkeys(list(text))
    ]

    entropy = -sum([
        p * np.log2(p)
        for p in prob
    ])

    return entropy

# =========================================================

def has_ip_address(url):

    ip_pattern = r"(?:\d{1,3}\.){3}\d{1,3}"

    return 1 if re.search(ip_pattern, url) else 0

# =========================================================

def detect_shortener(url):

    for service in SHORTENING_SERVICES:
        if service in url:
            return 1

    return 0

# =========================================================

def suspicious_keyword_count(url):

    url = url.lower()

    return sum(
        word in url
        for word in SUSPICIOUS_KEYWORDS
    )

# =========================================================

def brand_keyword_count(url):

    url = url.lower()

    return sum(
        word in url
        for word in BRAND_KEYWORDS
    )

# =========================================================

def tld_risk(tld):

    return 1 if str(tld).lower() in HIGH_RISK_TLDS else 0

# =========================================================

def url_depth(url):

    try:
        path = urlparse(url).path
        return path.count('/')

    except:
        return 0

# =========================================================
# MAIN FEATURE EXTRACTION
# =========================================================

def extract_features(url):

    url = normalize_url(url)

    parsed = urlparse(url)

    extracted = tldextract.extract(url)

    features = {}

    # =====================================================
    # BASIC FEATURES
    # =====================================================

    features["url_length"] = len(url)

    features["has_ip"] = has_ip_address(url)

    features["count_@"] = url.count("@")

    features["count_-"] = url.count("-")

    features["count__"] = url.count("_")

    features["count_?"] = url.count("?")

    features["count_="] = url.count("=")

    features["count_&"] = url.count("&")

    features["count_%"] = url.count("%")

    features["count_."] = url.count(".")

    features["count_/"] = url.count("/")

    # =====================================================
    # SUBDOMAIN COUNT
    # =====================================================

    try:

        domain_parts = parsed.netloc.split('.')

        features["subdomain_count"] = max(
            len(domain_parts) - 2,
            0
        )

    except:

        features["subdomain_count"] = 0

    # =====================================================
    # ENTROPY
    # =====================================================

    features["entropy"] = calculate_entropy(url)

    # =====================================================
    # DIGIT / LETTER FEATURES
    # =====================================================

    features["digit_count"] = sum(
        c.isdigit()
        for c in url
    )

    features["letter_count"] = sum(
        c.isalpha()
        for c in url
    )

    # =====================================================
    # HTTPS
    # =====================================================

    features["has_https"] = (
        1 if parsed.scheme == "https"
        else 0
    )

    # =====================================================
    # LENGTH FEATURES
    # =====================================================

    features["hostname_length"] = len(
        parsed.netloc
    )

    features["path_length"] = len(
        parsed.path
    )

    features["query_length"] = len(
        parsed.query
    )

    # =====================================================
    # SHORTENER
    # =====================================================

    features["is_shortened"] = detect_shortener(url)

    # =====================================================
    # SUSPICIOUS KEYWORDS
    # =====================================================

    features["suspicious_keyword_count"] = (
        suspicious_keyword_count(url)
    )

    # =====================================================
    # DOMAIN LENGTH
    # =====================================================

    features["domain_length"] = len(
        parsed.netloc
    )

    # =====================================================
    # PARAMETER FEATURES
    # =====================================================

    features["parameter_count"] = url.count("&")

    features["fragment_count"] = url.count("#")

    features["equal_sign_count"] = url.count("=")

    features["percent_count"] = url.count("%")

    features["hyphen_count"] = url.count("-")

    features["underscore_count"] = url.count("_")

    features["dot_count"] = url.count(".")

    features["slash_count"] = url.count("/")

    # =====================================================
    # IP ADDRESS
    # =====================================================

    features["has_ip_address"] = has_ip_address(url)

    # =====================================================
    # TLD RISK
    # =====================================================

    tld = extracted.suffix

    features["tld_risk"] = tld_risk(tld)

    # =====================================================
    # RAW CATEGORICAL FEATURES
    # =====================================================

    features["scheme"] = parsed.scheme

    features["tld"] = tld

    # =====================================================
    # ADVANCED FEATURES
    # =====================================================

    features["digit_ratio"] = (
        features["digit_count"]
        /
        (features["url_length"] + 1)
    )

    features["special_char_ratio"] = (
        (
            features["count_@"] +
            features["count_-"] +
            features["count_?"] +
            features["count_="] +
            features["count_&"] +
            features["count_%"]
        )
        /
        (features["url_length"] + 1)
    )

    features["url_depth"] = url_depth(url)

    features["brand_keyword_count"] = (
        brand_keyword_count(url)
    )

    features["url_domain_ratio"] = (
        features["url_length"]
        /
        (features["domain_length"] + 1)
    )

    features["randomness_score"] = (
        features["entropy"]
        *
        features["digit_ratio"]
    )

    return features