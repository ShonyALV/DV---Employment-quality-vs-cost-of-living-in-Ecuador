"""Shared constants and helpers for the data pipeline.

Every script in src/ imports from here, so paths, the study period and the city list are defined once.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import unicodedata
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
QA = PROCESSED / "qa"                      # quality reports (aggregates only), committed with the data
REFERENCE = ROOT / "data" / "reference"    # small hand-curated tables with sources (e.g. minimum wage)

BASKET_RAW = RAW / "canasta"
LABOUR_MONTHLY = RAW / "inec" / "labour_tabulados" / "monthly_2026_04" / "202604_Tabulados_Mercado_Laboral_CSV"
LABOUR_QUARTERLY = RAW / "inec" / "labour_tabulados" / "quarterly"

# ---------------------------------------------------------------- study period (CLAUDE.md §5)
START = pd.Timestamp("2020-09-01")
END = pd.Timestamp("2026-04-01")           # month start of the last month included
MONTHS = pd.date_range(START, END, freq="MS")

# INEC recalculated ENEMDU labour indicators from Sep 2020 to May 2021 (ecuadorencifras.gob.ec, verified
# by web search on 2026-12-02). Used to shade that period in the dashboard.
RECALC_START = pd.Timestamp("2020-09-01")
RECALC_END = pd.Timestamp("2021-05-01")

# The five self-representing cities, in INEC's order (ENEMDU `dominio` codes 1-5).
CITIES = ["Quito", "Guayaquil", "Cuenca", "Machala", "Ambato"]

SPANISH_MONTHS = {
    "ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6, "JULIO": 7,
    "AGOSTO": 8, "SEPTIEMBRE": 9, "SETIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12,
}
SPANISH_MONTH_ABBR = {
    "ene": 1, "feb": 2, "mar": 3, "abr": 4, "may": 5, "jun": 6, "jul": 7, "ago": 8,
    "sep": 9, "sept": 9, "set": 9, "oct": 10, "nov": 11, "dic": 12,
}


# ---------------------------------------------------------------- text and numbers
def strip_accents(text: str) -> str:
    """'MISCELÁNEOS' -> 'MISCELANEOS'. INEC files are not consistent with accents."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))


def norm(text) -> str:
    """Upper case, no accents, single spaces. Used to compare INEC labels."""
    return " ".join(strip_accents(str(text)).upper().split())


def read_text(path: Path) -> str:
    """INEC CSVs are UTF-8 in some years and Windows-1252 in others."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("latin-1")


def to_number(series: pd.Series, decimal: str = ".") -> pd.Series:
    """Parse INEC numbers. decimal=',' for files like '64,7' or ' 12.022.763 ' (dot = thousands)."""
    s = series.astype("string").str.strip().replace({"": pd.NA, "-": pd.NA})
    if decimal == ",":
        s = s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    else:
        s = s.str.replace(",", "", regex=False)
    return pd.to_numeric(s, errors="coerce")


# ---------------------------------------------------------------- archives
def archive_kind(path: Path) -> str:
    """Detect the archive format by its first bytes (magic numbers), not by the file extension.

    INEC ships some RAR archives with a '.zip' name, so the extension cannot be trusted.
    """
    head = path.read_bytes()[:8]
    if head.startswith(b"PK\x03\x04") or head.startswith(b"PK\x05\x06"):
        return "zip"
    if head.startswith(b"Rar!\x1a\x07"):
        return "rar"
    raise ValueError(f"Unknown archive format (magic bytes {head[:4]!r}): {path.name}")


def _bsdtar() -> str:
    """Find a tar that can read RAR (bsdtar/libarchive). GNU tar (Git Bash, most Linux) cannot."""
    candidates = [shutil.which("bsdtar"), r"C:\Windows\System32\tar.exe", shutil.which("tar")]
    for tool in candidates:
        if not tool or not Path(tool).exists():
            continue
        out = subprocess.run([tool, "--version"], capture_output=True, text=True)
        if "bsdtar" in (out.stdout + out.stderr).lower():
            return tool
    raise RuntimeError("No bsdtar found to open RAR files. Windows 10+ ships one as "
                       r"C:\Windows\System32\tar.exe; on Linux install libarchive-tools.")


def extract(archive: Path, dest: Path) -> None:
    """Extract a ZIP or RAR archive into dest."""
    kind = archive_kind(archive)
    dest.mkdir(parents=True, exist_ok=True)
    if kind == "zip":
        with zipfile.ZipFile(archive) as z:
            z.extractall(dest)
        return
    res = subprocess.run([_bsdtar(), "-xf", str(archive), "-C", str(dest)], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Could not extract {archive.name}: {res.stderr.strip()[:300]}")


# ---------------------------------------------------------------- statistics
def weighted_median(values, weights) -> float:
    """Weighted median: the smallest value whose cumulative weight reaches half of the total weight.

    With equal weights and an even count this returns the lower middle value (no averaging), which keeps
    the result an observed amount.
    """
    v = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    ok = ~(np.isnan(v) | np.isnan(w)) & (w > 0)
    v, w = v[ok], w[ok]
    if v.size == 0:
        return float("nan")
    order = np.argsort(v, kind="mergesort")
    v, w = v[order], w[order]
    cum = np.cumsum(w)
    return float(v[np.searchsorted(cum, 0.5 * cum[-1])])


# ---------------------------------------------------------------- output
def write_csv(df: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, lineterminator="\n", float_format="%.4f")
    print(f"  wrote {path.relative_to(ROOT)} ({len(df)} rows)")


def write_json(obj, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)}")


def enemdu_dir() -> Path:
    """Folder with ENEMDU person-level microdata (outside the repository). Never copy files from it."""
    value = os.environ.get("ENEMDU_DIR")
    if not value:
        raise RuntimeError("Set the environment variable ENEMDU_DIR to the folder with the ENEMDU microdata.")
    path = Path(value)
    if ROOT in path.resolve().parents or path.resolve() == ROOT:
        raise RuntimeError("ENEMDU_DIR must be outside the repository (person-level data).")
    return path
