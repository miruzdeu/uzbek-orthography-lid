"""Uzbek orthography variants. All functions are pure and unit-tested.

Canonical Latin follows the character recommendations usually given for the 1995 alphabet:
o/g + U+02BB (turned comma) for the letters, U+02BC for the tutuq belgisi (glottal/hard sign).
"""
import re

APOS = "'`\u00b4\u2018\u2019\u201b\u02bb\u02bc\u2032\uff07"
_LETTER = re.compile(rf"(?<=[oOgG])[{APOS}]")
_TUTUQ = re.compile(rf"(?<=[^\W\d_])[{APOS}](?=[^\W\d_])")
LAT_VARIANTS = {            # letter mark, tutuq mark
    "lat_ascii":    ("'", "'"),
    "lat_backtick": ("`", "'"),
    "lat_2018":     ("\u2018", "\u2019"),
    "lat_2019":     ("\u2019", "\u2019"),
    "lat_02BB":     ("\u02bb", "\u02bc"),
    "lat_none":     ("", ""),
}
REFORMS = {                 # glyphs replacing oʻ gʻ sh ch
    "draft_macron": ("ō", "ḡ", "ş", "ç"),
    "reform_2026": ("ö", "ğ", "ş", "ç"),
    "alt_tilde":  ("õ", "ğ", "ş", "ç"),
}


def canon(text):
    """Any Latin apostrophe spelling -> canonical U+02BB / U+02BC."""
    text = _LETTER.sub("\u02bb", text)
    # a mark already mapped to U+02BB after o/g is protected here
    return _TUTUQ.sub(lambda m: m.group() if m.group() == "\u02bb" and
                      text[m.start() - 1] in "oOgG" else "\u02bc", text)


def to_variant(text, name):
    c = canon(text)
    if name in LAT_VARIANTS:
        a, b = LAT_VARIANTS[name]
        return c.replace("\u02bb", a).replace("\u02bc", b)
    o, g, s, ch = REFORMS[name]
    pairs = [("oʻ", o), ("Oʻ", o.upper()), ("gʻ", g), ("Gʻ", g.upper()),
             ("sh", s), ("Sh", s.upper()), ("SH", s.upper()),
             ("ch", ch), ("Ch", ch.upper()), ("CH", ch.upper())]
    for x, y in pairs:
        c = c.replace(x, y)
    return c.replace("\u02bc", "\u2019")


_INV = str.maketrans({"ō": "oʻ", "Ō": "Oʻ", "ö": "oʻ", "Ö": "Oʻ", "õ": "oʻ", "Õ": "Oʻ",
                      "ḡ": "gʻ", "Ḡ": "Gʻ", "ğ": "gʻ", "Ğ": "Gʻ", "ş": "sh", "Ş": "Sh",
                      "ç": "ch", "Ç": "Ch"})


def new_to_canon(text):
    return canon(text.translate(_INV))


def is_cyrillic(text):
    cy = len(re.findall(r"[\u0400-\u04ff]", text))
    return cy > len(re.findall(r"[A-Za-z]", text))


def normalise(text, translit=None):
    """Everything -> canonical Latin. translit: a UzTransliterator instance for Cyrillic."""
    if translit is not None and is_cyrillic(text):
        text = translit.transliterate(text, from_="cyr", to="lat")
    return new_to_canon(text)
