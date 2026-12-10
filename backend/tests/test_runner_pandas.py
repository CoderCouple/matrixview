"""The code runner with pandas: tables in steps/memory, copy-on-write, op animations, sandbox."""

import subprocess
import sys
import textwrap

import pytest

from flowviz.runner import Rejected, execute, validate

PEOPLE = 'people = pd.DataFrame({"id": [1, 2, 3, 4], "name": ["Ana", "Ben", "Chen", "Dev"], "city": ["Paris", "Tokyo", "Paris", "Lima"]})\n'
ORDERS = 'orders = pd.DataFrame({"id": [1, 2, 2, 4], "amount": [20.0, 35.5, 12.0, 50.0]})\n'
SALES = 'df = pd.DataFrame({"city": ["Paris", "Tokyo", "Paris", "Lima"], "units": [3, 5, 2, 7], "price": [2.5, 4.0, 4.0, 2.5]})\n'


def run(code):
    r = execute(code, lib="pandas")
    assert r["error"] is None, r["error"]
    return r


def step_at(r, line):
    return [s for s in r["steps"] if s["line"] == line][-1]


def var(step, name):
    return next(v for v in step["vars"] if v["name"] == name)


def objects(step):
    return {o["names"][0]: o for o in step["memory"]["objects"]}


def test_dataframe_is_a_table_in_vars_and_memory():
    r = run("import pandas as pd\n" + SALES + "s = df['units']\nn = df['units'].sum()\n")
    v = var(step_at(r, 2), "df")
    assert v["kind"] == "tensor" and v["shape"] == [4, 3] and v["dtype"] == "DataFrame"
    t = v["tensor"]
    assert t["kind"] == "table" and [c["name"] for c in t["columns"]] == ["city", "units", "price"]
    assert t["data"][:3] == ["Paris", 3, 2.5] and t["index"]["labels"] == [0, 1, 2, 3]
    s = var(step_at(r, 3), "s")
    assert s["tensor"]["kind"] == "series" and s["dtype"] == "int64" and s["shape"] == [4]
    assert var(step_at(r, 4), "n")["kind"] == "value" and "17" in var(step_at(r, 4), "n")["repr"]
    o = objects(step_at(r, 2))["df"]
    assert o["kind"] == "table" and o["tensor"]["kind"] == "table" and o["bytes"] > 0
    assert "pandas.DataFrame" in step_at(r, 2)["explanation"]


def test_groupby_maps_onto_the_catalog_and_animates():
    r = run("import pandas as pd\n" + SALES + "g = df.groupby('city')['units'].sum()\nm = df.groupby('city')['price'].agg('mean')\n")
    st = step_at(r, 3)
    assert st["op"] == "groupby_agg"
    assert st["opCall"] == {"op": "groupby_agg", "inputs": {"df": "df"}, "params": {"by": "city", "value": "units", "agg": "sum"}}
    anim = st["animation"]
    assert anim["op"] == "groupby_agg" and anim["edges"]  # traced on the user's own table
    out = next(t for t in anim["tensors"] if t["role"] == "output")
    assert out["kind"] == "series" and out["index"]["labels"] == ["Lima", "Paris", "Tokyo"] and out["data"] == [7, 5, 5]
    assert "SeriesGroupBy.sum" in st["explanation"]
    assert step_at(r, 4)["opCall"]["params"]["agg"] == "mean"


def test_merge_concat_pivot_sort_filter_animate():
    r = run(
        "import pandas as pd\n" + PEOPLE + ORDERS
        + "both = pd.merge(people, orders, on='id', how='inner')\n"
        + "left = people.merge(orders, on='id', how='left')\n"
        + "wide = both.pivot_table(index='city', columns='name', values='amount', aggfunc='sum')\n"
        + "stacked = pd.concat([people, people], ignore_index=True)\n"
        + "ranked = orders.sort_values('amount', ascending=False)\n"
        + "big = orders[orders['amount'] > 15]\n"
        + "up = people['name'].str.upper()\n"
    )
    expect = {4: "merge", 5: "merge", 6: "pivot_table", 7: "concat_rows", 8: "sort_values", 9: "filter_rows", 10: "str_upper"}
    for line, op in expect.items():
        st = step_at(r, line)
        assert st["op"] == op, (line, st["op"])
        assert st["animation"] and st["animation"]["op"] == op, line
    assert step_at(r, 5)["opCall"]["params"] == {"on": "id", "how": "left"}
    assert step_at(r, 9)["opCall"]["params"] == {"column": "amount", "threshold": 15.0}


def test_animation_dropped_when_the_catalog_op_would_differ():
    # head() defaults to 5 rows, the catalog op to 3: the replay must not claim to be this line
    r = run("import pandas as pd\n" + SALES + "h = df.head()\n")
    st = step_at(r, 3)
    assert st["op"] == "head" and st["animation"] is None


def test_copy_on_write_shares_until_a_write():
    r = run(
        "import pandas as pd\n" + SALES
        + "col = df['units']\n"        # 3: shares df's int block
        + "renamed = df.rename(columns={'units': 'qty'})\n"  # 4: lazy copy, shares everything
        + "copy = df.copy()\n"          # 5: a real copy
        + "col.iloc[0] = 100\n"         # 6: copy-on-write: col gets its own block
        + "renamed.loc[0, 'qty'] = 9\n" # 7
    )
    by = objects(step_at(r, 5))
    assert by["col"]["storage"] == by["df"]["storage"] == by["renamed"]["storage"]
    assert by["col"]["isView"] and by["renamed"]["isView"] and not by["df"]["isView"]
    assert by["copy"]["storage"] != by["df"]["storage"] and not by["copy"]["isView"]
    assert step_at(r, 5)["memory"]["storages"] == 2

    after = step_at(r, 6)
    by = objects(after)
    assert by["col"]["storage"] != by["df"]["storage"]  # col was copied before the write
    mutated = {o["names"][0] for o in after["memory"]["objects"] if o["oid"] in after["memory"]["mutated"]}
    assert mutated == {"col"}  # df and renamed did not change
    assert var(after, "col")["tensor"]["data"][0] == 100
    assert "Copy-on-write" in after["explanation"]

    last = step_at(r, 7)
    df_vals = objects(last)["df"]["tensor"]["data"]
    assert df_vals[1] == 3  # df's units are untouched by both writes
    assert {o["names"][0] for o in last["memory"]["objects"] if o["oid"] in last["memory"]["mutated"]} == {"renamed"}


def test_new_column_and_column_rename_are_allowed():
    r = run("import pandas as pd\n" + SALES + "df['revenue'] = df['units'] * df['price']\ndf.columns = ['c', 'u', 'p', 'r']\n")
    assert var(step_at(r, 3), "df")["shape"] == [4, 4]
    assert [c["name"] for c in var(step_at(r, 4), "df")["tensor"]["columns"]] == ["c", "u", "p", "r"]


def test_set_index_is_allowed_but_set_option_is_not():
    r = run("import pandas as pd\n" + PEOPLE + "by_name = people.set_index('name')\n")
    assert var(step_at(r, 3), "by_name")["tensor"]["index"]["labels"] == ["Ana", "Ben", "Chen", "Dev"]
    assert step_at(r, 3)["animation"]["op"] == "set_index"
    with pytest.raises(Rejected):
        validate("import pandas as pd\npd.set_option('display.width', 10)", "pandas")
    with pytest.raises(Rejected):
        validate("import numpy as np\nnp.set_printoptions(precision=2)", "pandas")


def test_multi_line_statement_is_one_step():
    r = run("import pandas as pd\ndf = pd.DataFrame({\n    'a': [1, 2],\n    'b': [3, 4],\n})\nn = len(df)\n")
    assert [s["line"] for s in r["steps"]] == [2, 6]
    assert r["steps"][0]["endLine"] == 5


def test_numpy_alongside_pandas_and_loops():
    r = run("import pandas as pd\nimport numpy as np\nframes = []\nfor i in range(2):\n    frames.append(pd.DataFrame({'x': np.arange(3) + i}))\nall_ = pd.concat(frames)\n")
    assert var(r["steps"][-1], "all_")["shape"] == [6, 1]


def test_error_is_reported_with_line():
    r = execute("import pandas as pd\n" + SALES + "x = df['nope']\n", lib="pandas")
    assert r["error"]["line"] == 3 and "KeyError" in r["error"]["message"]
    r = execute("import pandas as pd\n" + SALES + "ok = 1\nm = pd.merge(df, df, on='missing')\n", lib="pandas")
    assert r["error"]["line"] == 4


def test_table_size_limit():
    r = execute("import pandas as pd\nimport numpy as np\nbig = pd.DataFrame(np.zeros((1000, 300)))\n", lib="pandas")
    assert r["error"] is not None and "limit" in r["error"]["message"]


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "import torch",
        "import pandas.io",
        "from pandas import read_csv",
        "from pandas.io import sql",
        "import pandas as pd\npd.read_csv('/etc/passwd')",
        "import pandas as pd\npd.read_pickle('x.pkl')",
        "import pandas as pd\npd.read_html('http://example.com')",
        "import pandas as pd\npd.read_sql('select 1', None)",
        "import pandas as pd\npd.DataFrame().to_csv('x.csv')",
        "import pandas as pd\npd.DataFrame().to_pickle('x.pkl')",
        "import pandas as pd\npd.DataFrame().to_parquet('x')",
        "import pandas as pd\npd.DataFrame().to_excel('x.xlsx')",
        "import pandas as pd\npd.Series([1]).to_json('x.json')",
        "import pandas as pd\npd.DataFrame().to_sql('t', None)",
        "import pandas as pd\npd.DataFrame().to_clipboard()",
        "import pandas as pd\npd.DataFrame().to_html()",
        "import pandas as pd\npd.eval('1 + 1')",
        "import pandas as pd\ndf = pd.DataFrame({'a': [1]})\ndf.eval('a + 1')",
        "import pandas as pd\ndf = pd.DataFrame({'a': [1]})\ndf.query('a > 0')",
        "import pandas as pd\npd.io.common",
        "import pandas as pd\npd.api.extensions",
        "import pandas as pd\npd.options.display.max_rows = 5",
        "import pandas as pd\npd.set_option('display.max_rows', 5)",
        "import pandas as pd\npd.get_option('display.max_rows')",
        "import pandas as pd\nwith pd.option_context('a', 1):\n    pass",
        "import pandas as pd\npd.ExcelWriter('x.xlsx')",
        "import pandas as pd\npd.HDFStore('x.h5')",
        "import pandas as pd\npd.DataFrame().plot()",
        "import pandas as pd\npd.plotting.scatter_matrix",
        "import pandas as pd\npd.DataFrame().style",
        "import pandas as pd\npd.util.hash_pandas_object",
        "import pandas as pd\npd.core.frame",
        "import pandas as pd\npd.testing.assert_frame_equal",
        "import pandas as pd\npd.test()",
        "import pandas as pd\npd.show_versions()",
        "import pandas as pd\npd.DataFrame().__class__",
        "import pandas as pd\npd.DataFrame()._mgr",
        "import pandas as pd\n'{0.__class__}'.format(pd)",
        "import numpy as np\nnp.load('x.npy')",
        "import numpy as np\nnp.save('x', np.ones(2))",
        "import numpy as np\nnp.test()",
    ],
)
def test_unsafe_pandas_rejected(code):
    with pytest.raises(Rejected):
        validate(code, "pandas")


@pytest.mark.parametrize(
    "line",
    [
        "df.agg('to_csv', '{out}')",
        "name = 'to_' + 'csv'\ndf.apply(name, path_or_buf='{out}')",
        "df.transform('save', '{out}')",  # pandas falls back to getattr(numpy, name)
        "df.groupby('a').agg('to_pickle', '{out}')",
        "df.rolling(2).agg('to_csv', '{out}')",
        "x = df.pivot_table(index='a', values='b', aggfunc='to_json')",
        "x = df.agg('__getattribute__', '_mgr')",
        "x = df['b'].apply('__class__')",
        "x = df.groupby('a').filter('__getattribute__')",
        "x = df.agg({{'b': '__reduce_ex__'}})",
        "x = df.agg(total=('b', '__getattribute__'))",
        "df.to_string(buf='{out}')",
    ],
)
def test_string_function_names_cannot_reach_io_or_private_attributes(line, tmp_path):
    out = tmp_path / "leak"
    code = "import pandas as pd\ndf = pd.DataFrame({'a': ['x', 'y', 'x'], 'b': [1, 2, 3]})\n" + line.format(out=out) + "\n"
    r = execute(code, lib="pandas")
    assert r["error"] is not None and "PermissionError" in r["error"]["message"], r["error"]
    assert not out.exists() and not list(tmp_path.iterdir())


def test_allowed_string_function_names_still_work():
    r = run("import pandas as pd\ndf = pd.DataFrame({'a': ['x', 'y', 'x'], 'b': [1, 2, 3]})\n"
            "s = df.groupby('a')['b'].agg('sum')\nc = df['b'].transform('cumsum')\nm = df.agg(['min', 'max'])\n")
    assert var(step_at(r, 3), "s")["tensor"]["data"] == [4, 2]
    assert var(step_at(r, 4), "c")["tensor"]["data"] == [1, 3, 6]


def _child(script: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-c", textwrap.dedent(script)], capture_output=True, text=True, timeout=120)


def test_runtime_stubs_block_writers_even_past_validation(tmp_path):
    out = tmp_path / "x.csv"
    p = _child(f"""
        import numpy as np, pandas as pd
        from flowviz.runner_libs import _harden_pandas
        _harden_pandas()
        df = pd.DataFrame({{"a": [1, 2]}})
        for f in (lambda: df.to_csv({str(out)!r}), lambda: df.to_pickle({str(out)!r}), lambda: pd.read_csv({str(out)!r}),
                  lambda: np.save({str(out)!r}, np.ones(2)), lambda: df.query("a > 1"), lambda: pd.eval("1+1")):
            try:
                f()
                print("ALLOWED")
            except PermissionError:
                print("blocked")
        print(repr(df), df.to_numpy().tolist(), df.to_dict())
    """)
    assert p.returncode == 0, p.stderr
    assert p.stdout.count("blocked") == 6 and "ALLOWED" not in p.stdout
    assert "[[1], [2]]" in p.stdout and not out.exists()


def test_audit_hook_blocks_files_processes_and_sockets(tmp_path):
    out = tmp_path / "w.txt"
    p = _child(f"""
        import os, socket, subprocess
        from flowviz.runner_libs import _install_audit_hook
        _install_audit_hook()
        tries = [lambda: open({str(out)!r}, "w"), lambda: open("/etc/hosts").read(), lambda: os.system("true"),
                 lambda: subprocess.run(["true"]), lambda: socket.socket().connect(("127.0.0.1", 9)),
                 lambda: os.remove({str(out)!r})]
        for f in tries:
            try:
                f()
                print("ALLOWED")
            except PermissionError:
                print("blocked")
        import json, decimal  # imports from the Python installation still work
        print("imports ok")
    """)
    assert p.returncode == 0, p.stderr
    assert p.stdout.count("blocked") == 6 and "ALLOWED" not in p.stdout and "imports ok" in p.stdout
    assert not out.exists()


def test_execute_endpoint_accepts_pandas():
    from fastapi.testclient import TestClient

    from flowviz.server import app

    client = TestClient(app)
    res = client.post("/api/execute", json={"backend": "pandas", "code": "import pandas as pd\ns = pd.Series([1, 2])\n"})
    assert res.status_code == 200 and res.json()["error"] is None
    bad = client.post("/api/execute", json={"backend": "pandas", "code": "import pandas as pd\npd.read_csv('x')\n"})
    assert bad.status_code == 400
