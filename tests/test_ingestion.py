from pathlib import Path

import pytest

from memoria_economica.ingestion.chunking import split
from memoria_economica.ingestion.readers import Block, clean, read_document, read_html
from memoria_economica.series.loaders import read_fred_annual, read_fred_inflation, read_fred_mean, read_world_bank


def test_clean_joins_hyphenated_words():
    assert clean("desem-\npleo  alto") == "desempleo alto"


def test_split_keeps_location_and_all_words():
    block = Block("página 3", " ".join(f"p{i}" for i in range(10)))
    chunks = split(block, words=4, overlap=1)
    assert {c.location for c in chunks} == {"página 3"}
    assert [c.text.split()[0] for c in chunks] == ["p0", "p3", "p6"]
    assert {w for c in chunks for w in c.text.split()} == {f"p{i}" for i in range(10)}


def test_split_rejects_overlap_not_smaller_than_size():
    with pytest.raises(ValueError):
        split(Block("página 1", "a b c"), words=3, overlap=3)


LONG = "uno dos tres cuatro cinco seis siete ocho"


def test_transcript_reads_only_the_speech(tmp_path: Path):
    path = tmp_path / "speech.html"
    path.write_text(
        f'<a>millercenter.org</a><p>menú {LONG}</p><div class="transcript-inner"><p>A &amp; B {LONG}</p><p>corto</p></div><p>pie {LONG}</p>',
        "utf-8",
    )
    assert [(b.location, b.text) for b in read_html(path)] == [("párrafo 1", f"A & B {LONG}")]


def test_html_keeps_main_content_and_skips_menus(tmp_path: Path):
    path = tmp_path / "page.html"
    path.write_text(f"<nav><p>menú {LONG}</p></nav><main><p>texto {LONG}</p></main><p>aviso {LONG}</p>", "utf-8")
    assert [b.text for b in read_html(path)] == [f"texto {LONG}"]


def test_unknown_format_is_rejected(tmp_path: Path):
    with pytest.raises(ValueError):
        read_document(tmp_path / "datos.docx")


def test_world_bank_empty_cell_is_missing_not_zero(tmp_path: Path):
    path = tmp_path / "bm.csv"
    path.write_text(
        '"Data Source","WDI",\n\n"Last Updated Date","2026",\n\n'
        '"Country Name","Country Code","Indicator Name","Indicator Code","2007","2008",\n'
        '"Spain","ESP","x","y","","11.25",\n',
        "utf-8-sig",
    )
    observations = list(read_world_bank(path, "x"))
    assert [(o.territory_id, o.year, o.value, o.location) for o in observations] == [
        ("ESP", 2008, 11.25, "fila 6, columna 2008")
    ]


def test_world_bank_stops_if_the_indicator_is_not_the_expected(tmp_path: Path):
    path = tmp_path / "bm.csv"
    path.write_text(
        '"Country Name","Country Code","Indicator Name","Indicator Code","2008",\n"Spain","ESP","GDP (constant 2020 US$)","y","1",\n',
        "utf-8-sig",
    )
    with pytest.raises(ValueError):
        list(read_world_bank(path, "GDP (constant 2015 US$)"))


def monthly(path: Path, values: dict[int, list[float]]) -> Path:
    lines = ["observation_date,X"]
    lines += [f"{y}-{m:02d}-01,{v}" for y, vs in values.items() for m, v in enumerate(vs, 1)]
    path.write_text("\n".join(lines) + "\n", "utf-8")
    return path


def test_fred_mean_skips_incomplete_years(tmp_path: Path):
    path = monthly(tmp_path / "x.csv", {1930: [4.0] * 6 + [6.0] * 6, 1931: [9.0] * 11})
    assert [(o.year, o.value, bool(o.method)) for o in read_fred_mean(path, "X")] == [(1930, 5.0, True)]


def test_fred_inflation_uses_annual_means(tmp_path: Path):
    path = monthly(tmp_path / "x.csv", {1920: [100.0] * 12, 1921: [90.0] * 12, 1923: [95.0] * 12})
    result = [(o.year, round(o.value, 6)) for o in read_fred_inflation(path, "X")]
    assert result == [(1921, -10.0)]  # 1923 no se calcula: falta 1922


def test_fred_annual_rejects_monthly_data(tmp_path: Path):
    path = monthly(tmp_path / "x.csv", {1930: [1.0] * 12})
    with pytest.raises(ValueError):
        list(read_fred_annual(path, "X"))


def test_page_ranges_are_read_from_the_corpus_config():
    from memoria_economica.config import page_ranges

    ranges = page_ranges()
    assert {1, 5, 11, 22, 68, 89} <= ranges["D41"] and not {6, 10, 23, 67, 90} & ranges["D41"]
