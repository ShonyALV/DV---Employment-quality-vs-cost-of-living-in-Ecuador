"""Unit tests on small synthetic inputs (no INEC files or microdata needed)."""
import zipfile

import numpy as np
import pandas as pd
import pytest

from src.build_basket_city import archive_month, parse_city_csv
from src.build_city_income import household_income, quarter_of
from src.build_employment import parse_period
from src.common import archive_kind, norm, to_number, weighted_median


# ---------------------------------------------------------------- common helpers
def test_weighted_median_equal_weights_returns_lower_middle():
    assert weighted_median([1, 2, 3, 4], [1, 1, 1, 1]) == 2
    assert weighted_median([5, 1, 3], [1, 1, 1]) == 3


def test_weighted_median_uses_weights():
    # 10 carries 90% of the weight, so it is the median
    assert weighted_median([1, 10], [1, 9]) == 10


def test_weighted_median_ignores_nan_and_empty():
    assert weighted_median([np.nan, 4, 6], [1, 1, 3]) == 6
    assert np.isnan(weighted_median([], []))


def test_archive_kind_uses_magic_bytes_not_extension(tmp_path):
    real_zip = tmp_path / "file.rar"                       # a ZIP with a misleading extension
    with zipfile.ZipFile(real_zip, "w") as z:
        z.writestr("a.txt", "x")
    assert archive_kind(real_zip) == "zip"
    fake_rar = tmp_path / "file.zip"                       # a RAR with a '.zip' name
    fake_rar.write_bytes(b"Rar!\x1a\x07\x01\x00" + b"\x00" * 20)
    assert archive_kind(fake_rar) == "rar"
    other = tmp_path / "x.zip"
    other.write_bytes(b"hello")
    with pytest.raises(ValueError):
        archive_kind(other)


def test_norm_and_numbers():
    assert norm("  Misceláneos ") == "MISCELANEOS"
    assert to_number(pd.Series(["64,7", " 12.022.763 ", "-", ""]), decimal=",").tolist()[:2] == [64.7, 12022763]
    assert to_number(pd.Series(["1,234.50"])).iloc[0] == 1234.5


# ---------------------------------------------------------------- view D parser
CITY_CSV = """,,,,,,
QUITO,,,,,,
  CANASTA FAMILIAR BÁSICA ,,,,,,
ABRIL 2026,,,,,,
"No.
Orden",Grupos y Subgrupos de Consumo,Variación Mensual (%),Costo Actual en Dólares,Distribución del ingreso actual**,x,
,,,,,En Dólares,% del Costo
1,TOTAL,0.55,865.22,899.73,-34.51,-3.99
2,ALIMENTOS Y BEBIDAS,1.41,295.47,303.74,-8.27,-0.96
3,Cereales y derivados,-1.26,67.07,67.20,-0.13,-0.02
16,VIVIENDA,0.13,206.72,208.84,-2.13,-0.25
21,INDUMENTARIA,2.14,63.82,85.04,-21.22,-2.45
26,MISCELÁNEOS,1.31,299.21,280.98,-1.74,-0.21
"""


def test_parse_city_csv_reads_cost_column_not_income_column():
    parsed = parse_city_csv(CITY_CSV)
    assert parsed["place"] == "QUITO"
    assert parsed["month"] == pd.Timestamp("2026-04-01")
    assert parsed["costs"] == {"Total": 865.22, "Food and beverages": 295.47, "Housing": 206.72,
                               "Clothing": 63.82, "Miscellaneous": 299.21}
    assert "Cereales" not in str(parsed["costs"])           # subgroups are ignored


def test_archive_month_from_name():
    from pathlib import Path
    assert archive_month(Path("4.Ipc_canastabasica_nacional_ciudades_sep_2020.zip")) == pd.Timestamp("2020-09-01")
    assert archive_month(Path("4.Ipc_canastabasica_nacional_ciudades_abr_2023.rar")) == pd.Timestamp("2023-04-01")


# ---------------------------------------------------------------- view A
def test_parse_period_variants():
    assert parse_period("sep-20") == pd.Timestamp("2020-09-01")
    assert parse_period("sept-18") == pd.Timestamp("2018-09-01")
    assert parse_period("mar15") == pd.Timestamp("2015-03-01")
    assert parse_period("dic-07") == pd.Timestamp("2007-12-01")


# ---------------------------------------------------------------- view C (synthetic people, not real data)
def _people(rows):
    cols = ["periodo", "id_hogar", "dominio", "condact", "ingrl", "fexp", "p04"]
    return pd.DataFrame(rows, columns=cols).astype(str).replace({"nan": None})


def test_household_income_rules():
    df = _people([
        # household A (Quito): head employed 500, spouse employed 300 -> 800
        ["202501", "A", 1, 1, 500, "10,5", 1], ["202501", "A", 1, 3, 300, "10,5", 2],
        # household B (Quito): one member did not answer (999999) -> excluded
        ["202501", "B", 1, 1, 999999, "7", 1], ["202501", "B", 1, 2, 400, "7", 2],
        # household C (Quito): net loss (-1) counts as 0, unpaid worker (blank) counts as 0 -> 200
        ["202501", "C", 1, 4, -1, "3", 1], ["202501", "C", 1, 5, None, "3", 2], ["202501", "C", 1, 1, 200, "3", 3],
        # household D (Quito): nobody employed -> not a labour-income household
        ["202501", "D", 1, 9, None, "4", 1],
        # household E: outside the five cities (dominio 6) -> dropped
        ["202501", "E", 6, 1, 900, "2", 1],
        # non-employed member with income is ignored
        ["202501", "A", 1, 9, 50, "10,5", 3],
    ])
    hh = household_income(df).set_index("hh")
    assert set(hh.index) == {"A", "B", "C"}
    assert hh.loc["A", "income"] == 800 and hh.loc["A", "w"] == 10.5 and hh.loc["A", "city"] == "Quito"
    assert bool(hh.loc["B", "no_answer"]) is True
    assert hh.loc["C", "income"] == 200


def test_quarter_of_requires_three_months_of_one_quarter():
    q = quarter_of(pd.DataFrame({"periodo": ["202507", "202508", "202509"]}))
    assert str(q) == "2025Q3"
    assert quarter_of(pd.DataFrame({"periodo": ["202605"]})) is None               # monthly file
    assert quarter_of(pd.DataFrame({"periodo": ["202512", "202601", "202602"]})) is None
