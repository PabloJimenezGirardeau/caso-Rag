"""Lectura de las series originales. Cada observación conserva su fila y columna."""

import csv
from dataclasses import dataclass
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


READERS: dict[str, Callable[[Path, str], Iterator[Observation]]] = {
    "banco_mundial": read_world_bank,
    "maddison": read_maddison,
    "fred_anual": read_fred_annual,
    "fred_media_anual": read_fred_mean,
    "fred_inflacion": read_fred_inflation,
}
