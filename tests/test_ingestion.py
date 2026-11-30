from pathlib import Path

import pytest

from memoria_economica.ingestion.chunking import split
from memoria_economica.ingestion.readers import Block, clean, read_document, read_transcript
from memoria_economica.series.loaders import read_world_bank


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


def test_transcript_reads_only_the_speech(tmp_path: Path):
    path = tmp_path / "speech.html"
    path.write_text('<p>menú</p><div class="transcript-inner"><p>Uno &amp; dos</p><p>Tres</p></div><p>pie</p>', "utf-8")
    assert [(b.location, b.text) for b in read_transcript(path)] == [("párrafo 1", "Uno & dos"), ("párrafo 2", "Tres")]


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
    observations = list(read_world_bank(path))
    assert [(o.territory_id, o.year, o.value, o.location) for o in observations] == [
        ("ESP", 2008, 11.25, "fila 6, columna 2008")
    ]
