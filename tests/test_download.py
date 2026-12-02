import hashlib
import importlib.util

import pytest

from memoria_economica.config import ROOT

spec = importlib.util.spec_from_file_location("download", ROOT / "scripts" / "download.py")
download = importlib.util.module_from_spec(spec)
spec.loader.exec_module(download)


def test_a_changed_file_is_not_accepted(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "ROOT", tmp_path)
    path = tmp_path / "data" / "raw" / "x.csv"
    records = {"data/raw/x.csv": {"sha256": hashlib.sha256(b"antes").hexdigest(), "fecha_descarga": "2026-11-30"}}
    with pytest.raises(ValueError, match="ha cambiado"):
        download.save(records, {"fuente_id": "S01", "url": "u"}, path, b"despues")
    assert not path.exists()


def test_the_same_file_keeps_its_record(tmp_path, monkeypatch):
    monkeypatch.setattr(download, "ROOT", tmp_path)
    path = tmp_path / "data" / "raw" / "x.csv"
    record = {"sha256": hashlib.sha256(b"igual").hexdigest(), "fecha_descarga": "2026-11-30"}
    records = {"data/raw/x.csv": dict(record)}
    download.save(records, {"fuente_id": "S01", "url": "u"}, path, b"igual")
    assert path.read_bytes() == b"igual" and records["data/raw/x.csv"] == record
