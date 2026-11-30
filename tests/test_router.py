import pytest

from memoria_economica.router import classify, find_years


@pytest.mark.parametrize(
    "text, expected",
    [
        ("entre 2008 y 2011", [2008, 2009, 2010, 2011]),
        ("de 1913 a 1915", [1913, 1914, 1915]),
        ("1929-1931", [1929, 1930, 1931]),
        ("en 1913 y en 1950", [1913, 1950]),
        ("en 1850", []),
    ],
)
def test_find_years(text, expected):
    assert find_years(text) == expected


def test_numeric_question():
    q = classify("¿Cómo evolucionó el desempleo en España entre 2008 y 2015?")
    assert (q.kind, q.territories, len(q.years)) == ("numerica", ["ESP"], 8)
    assert [i["clave"] for i in q.indicators] == ["desempleo"]


def test_paro_is_unemployment():
    assert [i["clave"] for i in classify("¿Cuál era la tasa de paro de España en 1905?").indicators] == ["desempleo"]


def test_longest_indicator_wins():
    q = classify("¿Cómo evolucionó el PIB real por habitante de España entre 2000 y 2023?")
    assert [i["clave"] for i in q.indicators] == ["pib_por_habitante"]


def test_mixed_and_historical():
    assert classify("¿Por qué subió la inflación en Alemania en 1923?").kind == "mixta"
    assert classify("¿Cómo cambió el sistema monetario tras Bretton Woods?").kind == "historica"


def test_decades():
    assert find_years("los anos ochenta") == list(range(1980, 1990))


def test_world_war_is_not_the_world():
    assert classify("¿Cómo se financió la Primera Guerra Mundial?").territories == []
    assert classify("¿Cuál fue la inflación mundial en 1990?").territories == ["WLD"]
