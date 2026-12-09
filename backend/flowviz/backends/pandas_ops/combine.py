"""Combine: stack, align and join tables (concat, join, merge on differently named keys, combine_first)."""

from __future__ import annotations

import numpy as np
import pandas as pd

from ... import tables
from ...core import OpSpec
from ...tables import Dataset, TableArg
from ..pandas_common import choice, source


# ---- extra sample tables that pair naturally with `people` and `sales_na` -----------------------


def _newcomers(n: int) -> pd.DataFrame:
    # Same idea as `people` but with an email column instead of city, so concat's join= matters.
    return pd.DataFrame({
        "id": [7, 8, 9, 10][:n],
        "name": ["Gus", "Hana", "Ivo", "Jun"][:n],
        "age": [27, 41, 36, 22][:n],
        "email": ["gus@mail.io", "hana@mail.io", "ivo@mail.io", "jun@mail.io"][:n],
    })


def _contacts(n: int) -> pd.DataFrame:
    # Keyed by person id; only some ids overlap with `people`, so alignment is visible.
    return pd.DataFrame({
        "id": [2, 3, 5, 1, 7, 4][:n],
        "email": ["ben@mail.io", "chen@mail.io", "eli@mail.io", "ana@mail.io", "gus@mail.io", "dev@mail.io"][:n],
        "plan": ["pro", "free", "pro", "free", "pro", "free"][:n],
    })


def _cities(n: int) -> pd.DataFrame:
    # The key column is called `town` here but `city` in `people`: merge needs left_on/right_on.
    return pd.DataFrame({
        "town": ["Paris", "Lima", "Oslo", "Tokyo"][:n],
        "country": ["France", "Peru", "Norway", "Japan"][:n],
    })


def _estimates(n: int) -> pd.DataFrame:
    # Backup guesses for sales_na's numeric columns; used only where sales_na has holes.
    return pd.DataFrame({
        "units": [4.0, 5.0, 3.0, 6.0, 4.0, 2.0, 6.0, 3.0, 5.0, 3.0][:n],
        "price": [2.5, 4.0, 4.0, 2.5, 3.0, 6.0, 4.0, 6.0, 2.5, 6.0][:n],
    })


tables.DATASETS.setdefault("newcomers", Dataset(_newcomers, 3, 4, "more people: id, name, age, email (no city)"))
tables.DATASETS.setdefault("contacts", Dataset(_contacts, 3, 6, "contact details per person id: email, plan"))
tables.DATASETS.setdefault("cities", Dataset(_cities, 3, 4, "towns and their country"))
tables.DATASETS.setdefault("estimates", Dataset(_estimates, 6, 10, "estimated units and price per sales row"))


API_NAMES = {
    "concat_rows": "pandas.concat",
    "concat_columns": "pandas.concat",
    "merge_left_right_on": "pandas.merge",
}

_ = np  # numpy is available to the generated code; keep the import explicit for readers

OPS: list[OpSpec] = [
    OpSpec(
        "concat_rows", "Combine",
        lambda people, newcomers, ignore_index, join: pd.concat([people, newcomers], ignore_index=ignore_index, join=join),
        [TableArg("people", "people"), TableArg("newcomers", "newcomers")],
        [choice("ignore_index", False, [False, True], "renumber rows 0..n-1 instead of keeping each table's labels"),
         choice("join", "outer", ["outer", "inner"], "keep every column (missing where absent) or only shared ones")],
        "pd.concat([{people}, {newcomers}], ignore_index={ignore_index}, join={join})",
        "Stack the rows of one table under another, lining columns up by name.",
        "rows of people, then rows of newcomers; out[r, col] = that row's col (missing if its table has no col)",
        source,
    ),
    OpSpec(
        "concat_columns", "Combine",
        lambda people, contacts, join: pd.concat([people, contacts], axis=1, join=join),
        [TableArg("people", "people", index="id"), TableArg("contacts", "contacts", index="id")],
        [choice("join", "outer", ["outer", "inner"], "keep every row label (union) or only labels in both")],
        "pd.concat([{people}, {contacts}], axis=1, join={join})",
        "Put tables side by side, lining rows up by their index label.",
        "out[id, col] = people[id, col] or contacts[id, col] (missing if that table has no row id)",
        source,
    ),
    OpSpec(
        "join", "Combine",
        lambda people, contacts, how: people.join(contacts, how=how),
        [TableArg("people", "people", index="id"), TableArg("contacts", "contacts", index="id")],
        [choice("how", "left", ["left", "inner", "outer", "right"], "which index labels to keep")],
        "{people}.join({contacts}, how={how})",
        "Add another table's columns, matching rows by index label.",
        "out[id] = people row id + contacts row id (contacts part missing if no such id)",
        source,
    ),
    OpSpec(
        "merge_left_right_on", "Combine",
        lambda people, cities, how: pd.merge(people, cities, left_on="city", right_on="town", how=how),
        [TableArg("people", "people"), TableArg("cities", "cities")],
        [choice("how", "inner", ["inner", "left", "right", "outer"], "which keys to keep")],
        "pd.merge({people}, {cities}, left_on='city', right_on='town', how={how})",
        "Join two tables whose key columns have different names; both key columns are kept.",
        "row = people row + cities row where people['city'] == cities['town']",
        source,
    ),
    OpSpec(
        "combine_first", "Combine",
        lambda sales, estimates: sales.combine_first(estimates),
        [TableArg("sales", "sales_na"), TableArg("estimates", "estimates")],
        [],
        "{sales}.combine_first({estimates})",
        "Fill the holes in one table with the values at the same row and column of another.",
        "out[r, c] = sales[r, c] if present, else estimates[r, c]",
        source,
    ),
]
