"""Lectura de las series originales. Cada observación conserva su fila y columna."""

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

FIRST_YEAR = 1900


@dataclass(frozen=True)
class Indicator:
    indicator_id: str
    name: str
    unit: str
    kind: str
    base_year: int | None = None


@dataclass(frozen=True)
class Observation:
    territory_id: str
    territory: str
    year: int
    value: float
    location: str


UNEMPLOYMENT = Indicator(
    "desempleo_nacional", "Tasa de desempleo (estimación nacional)", "% de la población activa", "tasa"
)
GDP_PER_CAPITA = Indicator(
    "pib_real_por_habitante", "PIB real por habitante", "dólares internacionales por habitante", "nivel", 2011
)


def read_world_bank(path: Path) -> Iterator[Observation]:
    """CSV del Banco Mundial: cuatro líneas de cabecera y una columna por año."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header: list[str] | None = None
        for row in reader:
            if header is None:
                if row and row[0] == "Country Name":
                    header = row
                continue
            for name, value in zip(header, row):
                # Una celda vacía es un dato ausente, no un cero.
                if name.isdigit() and int(name) >= FIRST_YEAR and value.strip():
                    location = f"fila {reader.line_num}, columna {name}"
                    yield Observation(row[1], row[0], int(name), float(value), location)


def read_maddison(path: Path) -> Iterator[Observation]:
    """Hoja «Full data» de Maddison: una fila por país y año."""
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = workbook["Full data"].iter_rows(values_only=True)
        header = next(rows)
        if tuple(header[:5]) != ("countrycode", "country", "region", "year", "gdppc"):
            raise ValueError(f"Cabecera inesperada en Maddison: {header}")
        for number, (code, country, _, year, gdppc, *_) in enumerate(rows, 2):
            if year is not None and int(year) >= FIRST_YEAR and gdppc is not None:
                yield Observation(code, country, int(year), float(gdppc), f"hoja Full data, fila {number}")
    finally:
        workbook.close()
