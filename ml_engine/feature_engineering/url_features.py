
import re
import ipaddress
from urllib.parse import urlsplit

import numpy as np
import pandas as pd

from sklearn.base import BaseEstimator, TransformerMixin


def extract_url_features(url):

    url = str(url).strip()

    if not url.startswith(("http://", "https://")):
        url = "http://" + url

    parsed = urlsplit(url)

    hostname = parsed.hostname or ""

    # URL length
    url_length = len(url)

    # Domain length
    domain_length = len(hostname)

    # Check whether domain is an IP address
    try:
        ipaddress.ip_address(hostname)
        is_domain_ip = 1
    except ValueError:
        is_domain_ip = 0

    # Number of subdomains
    subdomain_count = max(0, len(hostname.split(".")) - 2)

    # Obfuscation features
    obfuscated_chars = len(re.findall(r"%[0-9a-fA-F]{2}", url))
    has_obfuscation = int(obfuscated_chars > 0)
    obfuscation_ratio = obfuscated_chars / max(url_length, 1)

    # Character counts
    letters = sum(char.isalpha() for char in url)
    digits = sum(char.isdigit() for char in url)

    equals_count = url.count("=")
    question_count = url.count("?")
    ampersand_count = url.count("&")

    special_chars = sum(
        not char.isalnum() for char in url
    )

    # Ratios
    letter_ratio = letters / max(url_length, 1)
    digit_ratio = digits / max(url_length, 1)
    special_char_ratio = special_chars / max(url_length, 1)

    # HTTPS
    is_https = int(parsed.scheme == "https")

    return {
        "URLLength": url_length,
        "DomainLength": domain_length,
        "IsDomainIP": is_domain_ip,
        "NoOfSubDomain": subdomain_count,
        "HasObfuscation": has_obfuscation,
        "NoOfObfuscatedChar": obfuscated_chars,
        "ObfuscationRatio": obfuscation_ratio,
        "NoOfLettersInURL": letters,
        "LetterRatioInURL": letter_ratio,
        "NoOfDegitsInURL": digits,
        "DegitRatioInURL": digit_ratio,
        "NoOfEqualsInURL": equals_count,
        "NoOfQMarkInURL": question_count,
        "NoOfAmpersandInURL": ampersand_count,
        "NoOfOtherSpecialCharsInURL": special_chars,
        "SpacialCharRatioInURL": special_char_ratio,
        "IsHTTPS": is_https
    }


class URLFeatureExtractor(BaseEstimator, TransformerMixin):

    def fit(self, X, y=None):
        return self

    def transform(self, X):

        urls = np.asarray(X).reshape(-1)

        features = [
            extract_url_features(url)
            for url in urls
        ]

        return pd.DataFrame(features).to_numpy()

    def get_feature_names_out(self, input_features=None):

        return np.array([
            "URLLength",
            "DomainLength",
            "IsDomainIP",
            "NoOfSubDomain",
            "HasObfuscation",
            "NoOfObfuscatedChar",
            "ObfuscationRatio",
            "NoOfLettersInURL",
            "LetterRatioInURL",
            "NoOfDegitsInURL",
            "DegitRatioInURL",
            "NoOfEqualsInURL",
            "NoOfQMarkInURL",
            "NoOfAmpersandInURL",
            "NoOfOtherSpecialCharsInURL",
            "SpacialCharRatioInURL",
            "IsHTTPS"
        ])
