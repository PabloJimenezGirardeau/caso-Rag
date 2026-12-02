import sqlite3

import pytest

from memoria_economica.config import INSUFFICIENT_EVIDENCE, database_path, model_path, settings
from memoria_economica.database import open_read_only
from memoria_economica.engine import Engine, number, render, years_label
from memoria_economica.retrieval import embeddings
from memoria_economica.retrieval.hybrid import fuse
from memoria_economica.series.query import query


def test_variants_are_never_mixed_and_the_most_complete_is_first(db):
    main, other = query(db, "desempleo", "ESP", [2008, 2009])
    assert (main.indicator_id, [p.value for p in main.points]) == ("bm_desempleo", [10.0, 18.0])
    assert (other.indicator_id, [p.value for p in other.points]) == ("oit_desempleo", [18.5])


def test_number_uses_spanish_format():
    assert number(3063.314) == "3 063,31"


def test_years_label_only_joins_consecutive_years():
    assert years_label([2008, 2009, 2010]) == "2008–2010"
    assert years_label([1913, 1950]) == "1913, 1950"


def test_change_in_points_for_rates_and_percent_for_levels(db):
    assert query(db, "desempleo", "ESP", [2008, 2009])[0].change() == (8.0, "puntos porcentuales")
    value, unit = query(db, "pib_por_habitante", "ESP", [2008, 2009])[0].change()
    assert (round(value, 6), unit) == (-5.0, "%")


def test_numeric_answer_shows_value_unit_and_location(engine):
    answer = engine.ask("¿Cuál fue el desempleo de España en 2008?")
    text = render(answer)
    assert answer.status == "respondida"
    assert all(part in text for part in ("España", "2008: 10,00", "%", "[S01, fila 1]"))


def test_missing_year_is_declared_not_invented(engine):
    answer = engine.ask("¿Cómo evolucionó el desempleo en España entre 2008 y 2010?")
    assert answer.status == "parcial"
    assert "sin dato en 2010" in render(answer)
    assert [p.year for p in answer.series[0].points] == [2008, 2009]


def test_excluded_value_is_explained(engine):
    text = render(engine.ask("¿Cuál era el PIB por habitante de España en 2009 y en 2010?"))
    assert "2009: 95,00" in text
    assert "2010 excluido, S01 publica un cero imposible" in text


def test_abstains_with_the_exact_sentence(engine):
    answer = engine.ask("¿Cuál era la tasa de paro de España en 1905?")
    assert answer.status == "sin_evidencia"
    assert render(answer).startswith(INSUFFICIENT_EVIDENCE)


def test_indicator_without_series_abstains(engine):
    assert engine.ask("¿Cuál fue la inflación de España en 2008?").status == "sin_evidencia"


def test_historical_answer_cites_page(engine):
    answer = engine.ask("¿Qué abrió el Plan de Estabilización de 1959?")
    assert answer.status == "respondida"
    assert answer.passages[0].location == "página 1"


def test_unrelated_question_abstains(engine):
    answer = engine.ask("¿Qué fue la conferencia de Bretton Woods?")
    assert answer.status == "sin_evidencia"
    assert not answer.passages


def test_database_built_with_another_model_is_rejected(db, monkeypatch):
    monkeypatch.setitem(settings()["embeddings"], "revision", "otra")
    with pytest.raises(ValueError):
        Engine(db)


def test_fusion_rewards_agreement():
    assert fuse([[1, 2, 3], [3, 1, 4]], constant=60, k=2) == [1, 3]


def test_database_is_read_only(db):
    with pytest.raises(sqlite3.OperationalError):
        db.execute("DELETE FROM observations")


@pytest.mark.skipif(not database_path().exists(), reason="requiere scripts/build.py")
def test_spanish_unemployment_matches_the_official_values():
    """Valores de la API del Banco Mundial (SL.UEM.TOTL.NE.ZS), consultados el 2026-11-30."""
    official = {2008: 11.254, 2009: 17.857, 2010: 19.86, 2011: 21.39, 2012: 24.789, 2013: 26.094, 2014: 24.441, 2015: 22.057}
    answer = Engine(open_read_only(database_path())).ask("¿Cómo evolucionó el desempleo en España entre 2008 y 2015?")
    assert {p.year: p.value for p in answer.series[0].points} == pytest.approx(official, abs=5e-4)


@pytest.mark.skipif(not (model_path() / "model.safetensors").exists(), reason="requiere scripts/download_model.py")
def test_spanish_question_is_closer_to_the_english_answer_than_to_an_unrelated_spanish_text():
    """El modelo cruza idiomas. Frases fijas: no depende de qué documentos haya en el corpus."""
    question, english, unrelated = embeddings.embed([
        "¿Qué anunció Roosevelt sobre los bancos en marzo de 1933?",
        "In March 1933 President Roosevelt announced that the banks would reopen after the banking holiday.",
        "La cosecha de trigo de Castilla fue abundante gracias a las lluvias de primavera.",
    ])
    assert question @ english > question @ unrelated + 0.2
