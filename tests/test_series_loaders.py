import json
from pathlib import Path

import pytest
from openpyxl import Workbook

from memoria_economica.series.loaders import read_eurostat, read_jst, read_jst_inflation, read_jst_trade, read_un
from memoria_economica.series.query import SeriesResult, rank


def excel(path: Path, rows: list[list]) -> Path:
    book = Workbook()
    for row in rows:
        book.active.append(row)
    book.save(path)
    return path


def test_un_keeps_only_gdp_rows_of_known_codes(tmp_path):
    path = excel(tmp_path / "un.xlsx", [
        ["GDP/breakdown at constant 2020 prices in US Dollars (all countries and regions)"],
        [],
        ["CountryID", "Country", "IndicatorName", 1990, 1991],
        [724, "Spain", "Gross Domestic Product (GDP)", 1.5, None],
        [724, "Spain", "Exports of goods and services", 9, 9],
        [99999, "Nowhere", "Gross Domestic Product (GDP)", 7, 7],
    ])
    result = [(o.territory_id, o.year, o.value) for o in read_un(path, "GDP/breakdown at constant 2020 prices in US Dollars")]
    assert result == [("ESP", 1990, 1.5)]


def test_un_stops_if_a_code_has_another_country(tmp_path):
    path = excel(tmp_path / "un.xlsx", [["Per Capita GDP"], [], ["Area/CountryID", "Area/Country", 1990], [724, "Portugal", 1.0]])
    with pytest.raises(ValueError, match="no «Spain»"):
        list(read_un(path, "Per Capita GDP"))


JST = [["year", "country", "iso", "cpi", "debtgdp", "imports", "exports", "gdp"],
       [1920, "Spain", "ESP", 100.0, 0.5, 10, 20, 100],
       [1921, "Spain", "ESP", 110.0, 0.6, None, 20, 100],
       [1923, "Spain", "ESP", 121.0, None, 5, 5, 50]]


def test_jst_debt_is_converted_to_percent_and_declared(tmp_path):
    observations = list(read_jst(excel(tmp_path / "jst.xlsx", JST), "debtgdp"))
    assert [(o.year, o.value) for o in observations] == [(1920, 50.0), (1921, 60.0)]
    assert all(o.method for o in observations)


def test_jst_inflation_needs_consecutive_years(tmp_path):
    observations = list(read_jst_inflation(excel(tmp_path / "jst.xlsx", JST), "cpi"))
    assert [(o.year, round(o.value, 6)) for o in observations] == [(1921, 10.0)]  # 1923 no: falta 1922


def test_jst_trade_skips_incomplete_rows(tmp_path):
    observations = list(read_jst_trade(excel(tmp_path / "jst.xlsx", JST), "gdp"))
    assert [(o.year, o.value) for o in observations] == [(1920, 30.0), (1923, 20.0)]


def test_eurostat_reads_json_stat_and_keeps_flags(tmp_path):
    path = tmp_path / "e.json"
    path.write_text(json.dumps({
        "label": "HICP - annual data", "id": ["freq", "geo", "time"], "size": [1, 2, 2],
        "dimension": {
            "freq": {"category": {"index": {"A": 0}}},
            "geo": {"category": {"index": {"ES": 0, "EA20": 1}, "label": {"ES": "Spain", "EA20": "Euro area"}}},
            "time": {"category": {"index": {"2010": 0, "2011": 1}}},
        },
        "value": {"0": 1.5, "3": 2.0}, "status": {"3": "p"},
    }), encoding="utf-8")
    result = [(o.territory_id, o.territory, o.year, o.value, o.method) for o in read_eurostat(path, "HICP")]
    assert result == [("ESP", "Spain", 2010, 1.5, ""), ("EA20", "Zona euro, 20 países (2023-2025)", 2011, 2.0, "marca de Eurostat «p»")]


def result(indicator: str, missing: int, priority: int) -> SeriesResult:
    return SeriesResult(indicator, indicator, "%", "tasa", None, "X", "X", "pais", priority, "S", "S", "I", "p",
                        missing=list(range(missing)))


def test_main_series_has_fewest_gaps_then_highest_priority():
    ranked = rank([result("b", 0, 2), result("a", 2, 1), result("c", 0, 1)])
    assert [r.indicator_id for r in ranked] == ["c", "b", "a"]


def test_weo_loads_only_real_years_and_names_groups(tmp_path):
    from memoria_economica.series.loaders import read_weo

    path = tmp_path / "weo.csv"
    header = "SERIES_CODE,COUNTRY,INDICATOR,LATEST_ACTUAL_ANNUAL_DATA,2023,2024,2025,2026\n"
    rows = [
        'ESP.LUR.A,Spain,Unemployment rate,2025,12.2,11.3,10.5,9.8',
        'IND.LUR.A,India,Unemployment rate,FY2024/25,5,4,3,2',
        'G110.LUR.A,Advanced Economies,Unemployment rate,,4.5,4.6,4.7,4.7',
        'ESP.PCPIPCH.A,Spain,Inflation,2025,3,2,2,2',
    ]
    path.write_text(header + "\n".join(rows) + "\n", "utf-8")
    got = [(o.territory_id, o.year, o.value) for o in read_weo(path, "LUR|Unemployment rate")]
    assert ("ESP", 2026, 9.8) not in got and ("ESP", 2025, 10.5) in got
    assert max(y for t, y, _ in got if t == "IND") == 2024
    assert max(y for t, y, _ in got if t == "FMI_G110") == 2024


def test_weo_stops_if_the_indicator_name_changes(tmp_path):
    from memoria_economica.series.loaders import read_weo

    path = tmp_path / "weo.csv"
    path.write_text("SERIES_CODE,COUNTRY,INDICATOR,LATEST_ACTUAL_ANNUAL_DATA,2024\nESP.LUR.A,Spain,Paro,2024,1\n", "utf-8")
    with pytest.raises(ValueError):
        list(read_weo(path, "LUR|Unemployment rate"))


def test_fpp_marks_the_debt_coverage(tmp_path):
    from memoria_economica.series.loaders import read_fpp

    book = Workbook()
    book.active.title = "data"
    for row in (["country", "isocode", "year", "GG_debt", "d"], ["Spain", "ESP", 1980, 0, 10.2], ["Spain", "ESP", 1995, 1, 63.4], ["Spain", "ESP", 1996, 1, None]):
        book.active.append(row)
    book.save(tmp_path / "fpp.xlsx")
    got = [(o.year, o.value, o.method) for o in read_fpp(tmp_path / "fpp.xlsx", "d")]
    assert got == [(1980, 10.2, "cobertura: gobierno central u otra (GG_debt = 0)"), (1995, 63.4, "cobertura: administraciones públicas")]
