
from pathlib import Path

import pandas as pd
import numpy as np
import pytest

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)


@pytest.fixture(scope="module")
def df():

    return pd.read_csv(
        DATA_FILE,
        dtype={"postal_code": "string"},
        parse_dates=["order_date", "ship_date"]
    )


# Test 1
def test_row_count(df):
    assert len(df) == 10194


# Test 2
def test_column_count(df):
    assert len(df.columns) == 40


# Test 3
def test_unique_row_ids(df):
    assert df["row_id"].is_unique


# Test 4
def test_no_missing_values(df):
    assert not df.isna().any().any()


# Test 5
def test_total_sales(df):
    assert df["sales"].sum() == pytest.approx(
        2326534.3543,
        rel=0,
        abs=0.01
    )


# Test 6
def test_total_profit(df):
    assert df["profit"].sum() == pytest.approx(
        292296.8146,
        rel=0,
        abs=0.01
    )


# Test 7
def test_total_quantity(df):
    assert df["quantity"].sum() == 38654


# Test 8
def test_unique_orders(df):
    assert df["order_id"].nunique() == 5111


# Test 9
def test_unique_customers(df):
    assert df["customer_id"].nunique() == 804


# Test 10
def test_product_keys(df):
    assert df["product_key"].nunique() == 1894


# Test 11
def test_returned_orders(df):

    returned = df.loc[
        df["is_returned"] == True,
        "order_id"
    ].nunique()

    assert returned == 296


# Test 12
def test_shipping_duration(df):

    assert df["shipping_days"].ge(0).all()

    expected = (
        df["ship_date"] - df["order_date"]
    ).dt.days

    assert (
        df["shipping_days"] == expected
    ).all()


# Test 13
def test_discount_range(df):
    assert df["discount"].between(0, 1).all()


# Test 14
def test_profit_margin(df):

    expected = (
        df["profit"] / df["sales"] * 100
    )

    assert np.allclose(
        df["profit_margin_pct"],
        expected,
        rtol=1e-9,
        atol=1e-9
    )


# Test 15
def test_product_mapping(df):

    mapping = df[
        [
            "product_key",
            "product_id",
            "product_name"
        ]
    ].drop_duplicates()

    assert mapping["product_key"].is_unique

    assert not mapping.duplicated(
        subset=["product_id", "product_name"]
    ).any()


# Test 16
def test_positive_sales(df):
    assert df["sales"].gt(0).all()


# Test 17
def test_positive_integer_quantities(df):

    assert df["quantity"].gt(0).all()

    assert (
        df["quantity"] % 1 == 0
    ).all()


# Test 18
def test_loss_making_flag(df):

    expected = df["profit"] < 0

    assert (
        df["is_loss_making"] == expected
    ).all()


# Test 19
def test_estimated_cost(df):

    expected = df["sales"] - df["profit"]

    assert np.allclose(
        df["estimated_cost"],
        expected
    )


# Test 20
def test_no_infinite_values(df):

    numeric = df.select_dtypes(
        include="number"
    )

    assert np.isfinite(
        numeric.to_numpy()
    ).all()
