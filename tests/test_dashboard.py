from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.models import build


def test_overview_matches_hand_calculated_january(sources, tmp_path):
    build(sources, tmp_path / "data/models/seed-42.duckdb")
    app_file = tmp_path / "app.py"
    app_file.write_bytes((Path(__file__).resolve().parents[1] / "app.py").read_bytes())
    app = AppTest.from_file(str(app_file), default_timeout=45).run()
    assert not app.exception
    app.selectbox[0].set_value(date(2025, 1, 1))
    app.selectbox[1].select_index(1)
    app.selectbox[2].select_index(1)
    app.run()
    assert not app.exception
    # January has a short delivery, one zero-stock day and five units at $5 at close.
    assert [m.value for m in app.metric] == ["0.00", "0", "3.23", "25"]
    assert app.dataframe[0].value["order_line_id"].tolist() == ["SO1"]
