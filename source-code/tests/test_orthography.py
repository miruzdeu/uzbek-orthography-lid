import pytest
from orthography import *

@pytest.mark.parametrize("m", list("'`‘’ʻ"))
def test_canon_all_marks(m):
    assert canon(f"o{m}zbek G{m}alaba") == "oʻzbek Gʻalaba"
def test_tutuq_kept_distinct():
    assert canon("ma'no e’lon") == "maʼno eʼlon"
def test_idempotent():
    s = "Oʻzbekiston maʼno bogʻ"; assert canon(canon(s)) == canon(s) == s
@pytest.mark.parametrize("v", list(LAT_VARIANTS)[:-1] + list(REFORMS))
def test_roundtrip(v):
    s = "oʻzbek togʻ shahar choy Gʻalaba Oʻsha maʼno"
    assert normalise(to_variant(s, v)) == s
def test_reform():
    assert to_variant("o'g'il shu choy", "draft_macron") == "ōḡil şu çoy"
def test_plain_quotes_untouched():
    assert canon("u 'salom' dedi") == "u 'salom' dedi"
def test_none_loses_information():
    assert to_variant("o'n", "lat_none") == to_variant("on", "lat_none")
def test_cyrillic_flag():
    assert is_cyrillic("Ўзбекистон") and not is_cyrillic("O'zbekiston")
