"""Lectura de las series originales. Cada observación conserva su fila y columna."""

import csv
import json
import tomllib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Callable, Iterator

FIRST_YEAR = 1900


@dataclass(frozen=True)
class Observation:
    territory_id: str
    territory: str
    year: int
    value: float
    location: str
    method: str = ""  # vacío si el valor es el publicado por la fuente


def read_world_bank(path: Path, original: str) -> Iterator[Observation]:
    """CSV del Banco Mundial: cuatro líneas de cabecera y una columna por año."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header: list[str] | None = None
        for row in reader:
            if header is None:
                if row and row[0] == "Country Name":
                    header = row
                continue
            if row[2] != original:
                raise ValueError(f"{path.name}: se esperaba «{original}» y pone «{row[2]}».")
            for name, value in zip(header, row):
                # Una celda vacía es un dato ausente, no un cero.
                if name.isdigit() and int(name) >= FIRST_YEAR and value.strip():
                    location = f"fila {reader.line_num}, columna {name}"
                    yield Observation(row[1], row[0], int(name), float(value), location)


def read_world_bank_kinds(path: Path) -> dict[str, str]:
    """Ficha de territorios: los agregados no tienen región."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)
        return {row["Country Code"]: "pais" if row["Region"].strip() else "agregado" for row in rows}


def read_maddison(path: Path, original: str) -> Iterator[Observation]:
    """Hoja «Full data» de Maddison: una fila por país y año."""
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["Full data"].iter_rows(values_only=True)
        header = next(rows)
        if tuple(header[:5]) != ("countrycode", "country", "region", "year", original):
            raise ValueError(f"Cabecera inesperada en Maddison: {header}")
        for number, (code, country, _, year, value, *_) in enumerate(rows, 2):
            if year is not None and int(year) >= FIRST_YEAR and value is not None:
                yield Observation(code, country, int(year), float(value), f"hoja Full data, fila {number}")
    finally:
        workbook.close()


def _read_fred(path: Path, original: str) -> dict[int, list[tuple[int, float]]]:
    """Valores de cada año con su número de fila."""
    years: dict[int, list[tuple[int, float]]] = {}
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader)
        if header != ["observation_date", original]:
            raise ValueError(f"{path.name}: cabecera inesperada {header}.")
        for date, value in reader:
            if value.strip() not in ("", "."):
                years.setdefault(int(date[:4]), []).append((reader.line_num, float(value)))
    return years


def _rows(values: list[tuple[int, float]]) -> str:
    return f"fila {values[0][0]}" if len(values) == 1 else f"filas {values[0][0]}–{values[-1][0]}"


def read_fred_annual(path: Path, original: str) -> Iterator[Observation]:
    for year, values in _read_fred(path, original).items():
        if len(values) != 1:
            raise ValueError(f"{path.name}: {year} tiene {len(values)} datos y la serie debería ser anual.")
        yield Observation("USA", "United States", year, values[0][1], _rows(values))


def _annual_means(path: Path, original: str) -> dict[int, tuple[float, str]]:
    """Media de los doce meses. Un año incompleto no se calcula."""
    return {
        year: (sum(v for _, v in values) / 12, _rows(values))
        for year, values in _read_fred(path, original).items()
        if len(values) == 12
    }


def read_fred_mean(path: Path, original: str) -> Iterator[Observation]:
    for year, (mean, location) in _annual_means(path, original).items():
        yield Observation("USA", "United States", year, mean, location, "media de los doce meses")


def read_fred_inflation(path: Path, original: str) -> Iterator[Observation]:
    """Variación entre las medias anuales de dos años seguidos y completos."""
    means = _annual_means(path, original)
    for year, (mean, location) in means.items():
        if year - 1 in means:
            change = 100 * (mean / means[year - 1][0] - 1)
            method = "variación entre las medias anuales del índice"
            yield Observation("USA", "United States", year, change, location, method)


# --- ONU: National Accounts Main Aggregates ---

GDP_ROW = "Gross Domestic Product (GDP)"


@lru_cache(maxsize=1)
def un_codes() -> dict[int, dict]:
    path = Path(__file__).resolve().parents[3] / "config" / "territories_un.toml"
    return {row["codigo"]: row for row in tomllib.loads(path.read_text(encoding="utf-8"))["onu"]}


def read_un(path: Path, original: str) -> Iterator[Observation]:
    """Excel de la ONU: una fila por territorio (y componente del PIB) y una columna por año."""
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        sheet = workbook.worksheets[0]
        rows = sheet.iter_rows(values_only=True)
        title = str(next(rows)[0] or "")
        if not title.startswith(original):
            raise ValueError(f"{path.name}: se esperaba «{original}» y el título es «{title}».")
        header: tuple | None = None
        for number, row in enumerate(rows, 2):
            if header is None:
                if row and str(row[0]).endswith("CountryID"):
                    header = row
                continue
            # Los archivos con desglose traen una fila por componente: solo interesa el PIB.
            if "IndicatorName" in header and row[header.index("IndicatorName")] != GDP_ROW:
                continue
            code = un_codes().get(row[0])
            if code is None:
                continue
            if row[1] != code["nombre_onu"]:
                raise ValueError(f"{path.name}, fila {number}: el código {row[0]} es «{row[1]}», no «{code['nombre_onu']}».")
            for name, value in zip(header, row):
                if isinstance(name, int) and name >= FIRST_YEAR and value is not None:
                    location = f"hoja {sheet.title}, fila {number}, columna {name}"
                    yield Observation(code["id"], code.get("nombre", row[1]), name, float(value), location)
    finally:
        workbook.close()


# --- Jordà-Schularick-Taylor ---

def _jst_rows(path: Path, columns: list[str]) -> Iterator[tuple[int, str, str, int, list]]:
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook.worksheets[0].iter_rows(values_only=True)
        header = next(rows)
        missing = [c for c in ("year", "country", "iso", *columns) if c not in header]
        if missing:
            raise ValueError(f"{path.name}: faltan las columnas {missing}.")
        index = [header.index(c) for c in columns]
        for number, row in enumerate(rows, 2):
            year = row[header.index("year")]
            if year is not None and int(year) >= FIRST_YEAR:
                yield number, row[header.index("iso")], row[header.index("country")], int(year), [row[i] for i in index]
    finally:
        workbook.close()


def read_jst(path: Path, original: str) -> Iterator[Observation]:
    """Una variable tal cual. «debtgdp» viene como ratio y se pasa a porcentaje."""
    factor, method = (100.0, "ratio de la fuente multiplicado por 100") if original == "debtgdp" else (1.0, "")
    for number, iso, country, year, (value,) in _jst_rows(path, [original]):
        if value is not None:
            yield Observation(iso, country, year, float(value) * factor, f"hoja Sheet1, fila {number}", method)


def read_jst_inflation(path: Path, original: str) -> Iterator[Observation]:
    """Variación anual del índice de precios entre dos años seguidos."""
    previous: dict[str, tuple[int, float]] = {}
    for number, iso, country, year, (cpi,) in _jst_rows(path, [original]):
        if cpi is None:
            continue
        before = previous.get(iso)
        if before and before[0] == year - 1 and before[1] > 0:
            change = 100 * (float(cpi) / before[1] - 1)
            yield Observation(iso, country, year, change, f"hoja Sheet1, filas {number - 1}–{number}",
                              "variación anual del índice de precios")
        previous[iso] = (year, float(cpi))


def read_jst_trade(path: Path, original: str) -> Iterator[Observation]:
    """(Importaciones + exportaciones) / PIB nominal × 100, todo en moneda nacional corriente."""
    for number, iso, country, year, (imports, exports, gdp) in _jst_rows(path, ["imports", "exports", original]):
        if None not in (imports, exports, gdp) and gdp:
            value = 100 * (float(imports) + float(exports)) / float(gdp)
            yield Observation(iso, country, year, value, f"hoja Sheet1, fila {number}",
                              "(importaciones + exportaciones) / PIB nominal × 100")


# --- Eurostat ---

EUROSTAT_GEO = {
    "AT": "AUT", "BE": "BEL", "BG": "BGR", "CH": "CHE", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
    "EE": "EST", "EL": "GRC", "ES": "ESP", "FI": "FIN", "FR": "FRA", "HR": "HRV", "HU": "HUN", "IE": "IRL",
    "IS": "ISL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD", "NO": "NOR",
    "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK", "TR": "TUR", "UK": "GBR",
    "US": "USA", "JP": "JPN", "ME": "MNE", "MK": "MKD", "AL": "ALB", "RS": "SRB", "BA": "BIH", "XK": "XKX",
    "LI": "LIE", "UA": "UKR", "MD": "MDA", "GE": "GEO",
}
# Agregados: el nombre recoge la composición que declara Eurostat.
EUROSTAT_GROUPS = {
    "EA": "Zona euro, composición cambiante (EA11-1999 … EA21-2026)",
    "EA20": "Zona euro, 20 países (2023-2025)",
    "EA21": "Zona euro, 21 países (desde 2026)",
    "EA19": "Zona euro, 19 países (2015-2022)",
    "EU27_2020": "Unión Europea, 27 países (desde 2020)",
    "EU28": "Unión Europea, 28 países (2013-2020)",
}


def read_eurostat(path: Path, original: str) -> Iterator[Observation]:
    """JSON-stat de Eurostat filtrado a una sola serie por territorio."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data.get("label", "").startswith(original):
        raise ValueError(f"{path.name}: se esperaba «{original}» y el título es «{data.get('label')}».")
    sizes = dict(zip(data["id"], data["size"]))
    if any(size != 1 for name, size in sizes.items() if name not in ("geo", "time")):
        raise ValueError(f"{path.name}: hay más de una serie por territorio {sizes}.")
    geos = data["dimension"]["geo"]["category"]
    years = data["dimension"]["time"]["category"]["index"]
    status = data.get("status", {})
    for geo, g in geos["index"].items():
        territory = EUROSTAT_GEO.get(geo, geo)
        if geo not in EUROSTAT_GEO and geo not in EUROSTAT_GROUPS:
            continue
        name = EUROSTAT_GROUPS.get(geo, geos["label"][geo])
        for year, t in years.items():
            key = str(g * sizes["time"] + t)
            if key in data["value"] and data["value"][key] is not None and int(year) >= FIRST_YEAR:
                flag = status.get(key, "")
                method = f"marca de Eurostat «{flag}»" if flag else ""
                yield Observation(territory, name, int(year), float(data["value"][key]), f"geo {geo}, año {year}", method)


READERS: dict[str, Callable[[Path, str], Iterator[Observation]]] = {
    "banco_mundial": read_world_bank,
    "maddison": read_maddison,
    "fred_anual": read_fred_annual,
    "fred_media_anual": read_fred_mean,
    "fred_inflacion": read_fred_inflation,
    "onu": read_un,
    "jst": read_jst,
    "jst_inflacion": read_jst_inflation,
    "jst_comercio": read_jst_trade,
    "eurostat": read_eurostat,
}

# Territorios agregados que no vienen en la ficha del Banco Mundial
GROUP_IDS = set(EUROSTAT_GROUPS)
