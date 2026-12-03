"""Copy the aggregated CSVs the dashboard reads into web/data/.

GitHub Pages publishes only the web/ folder, so the dashboard cannot read ../data/processed directly.
The copies are byte-identical (checked in tests/test_outputs.py).

Run:  python -m src.export_web
"""
import shutil

from src.common import PROCESSED, REFERENCE, ROOT

WEB_DATA = ROOT / "web" / "data"
FILES = [
    PROCESSED / "employment_rates_monthly.csv",   # View A
    PROCESSED / "basket_vs_sbu_monthly.csv",      # View B
    PROCESSED / "city_income_quarterly.csv",      # View C
    PROCESSED / "basket_by_city_monthly.csv",     # View D
    REFERENCE / "minimum_wage_sbu.csv",           # sources of the SBU values (data page)
]


def export() -> None:
    print("Export to web/data/")
    WEB_DATA.mkdir(parents=True, exist_ok=True)
    for src in FILES:
        shutil.copyfile(src, WEB_DATA / src.name)
        print(f"  copied {src.relative_to(ROOT)}")


if __name__ == "__main__":
    export()
