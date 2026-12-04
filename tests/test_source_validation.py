import pandas as pd
import pytest

from src.validation import validate


def test_short_closures_and_open_lines(sources):
    result = validate(sources)
    assert result["closing_units"] == 5
    assert result["closing_open_purchase_units"] == 7
    assert result["closing_open_sales_units"] == 8


@pytest.mark.parametrize("column", ["on_hand_qty", "on_order_qty", "backorder_qty"])
def test_intermediate_balance_corruption(sources, column):
    path = sources / "inventory_daily.csv"
    df = pd.read_csv(path)
    df.loc[2, column] += 1
    df.to_csv(path, index=False)
    with pytest.raises(ValueError, match=column):
        validate(sources)
