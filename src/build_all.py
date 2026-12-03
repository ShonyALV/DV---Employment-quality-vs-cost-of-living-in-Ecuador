"""Run the whole pipeline in order.

    python -m src.build_all

View C needs the ENEMDU microdata (environment variable ENEMDU_DIR). Without it, the committed
data/processed/city_income_quarterly.csv is kept and a warning is printed.
"""
import os

from src import build_basket_city, build_basket_sbu, build_city_income, build_employment, export_web


def main() -> None:
    build_employment.build()          # View A
    build_basket_city.build()         # View D (also the denominator of C)
    build_basket_sbu.build()          # View B
    if os.environ.get("ENEMDU_DIR"):
        build_city_income.build()     # View C
    else:
        print("View C skipped: ENEMDU_DIR is not set (keeping the committed city_income_quarterly.csv).")
    export_web.export()               # copies for the dashboard (web/data/)


if __name__ == "__main__":
    main()
