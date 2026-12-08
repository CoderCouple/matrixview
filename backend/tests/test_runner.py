"""Code runner: step-by-step results, statuses, errors, safety, limits."""

import pytest
from fastapi.testclient import TestClient

from flowviz.runner import Rejected, execute, validate
from flowviz.server import app

client = TestClient(app)

SCRIPT = """import torch
import torch.nn.functional as F

z = torch.zeros(5)
o = torch.ones(2, 3)
a = torch.arange(6.).reshape(2, 3)
b = torch.ones(3, 2)
c = a @ b
d = c + torch.tensor([1., 2.])
s = torch.sum(d, dim=1)
r = a.reshape(3, 2)
z = z + 1
print(s)
"""


def run(code):
    r = execute(code)
    return r, {s["source"]: s for s in r["steps"]}


def var(step, name):
    return next(v for v in step["vars"] if v["name"] == name)


def test_steps_shapes_and_ops():
    r, by = run(SCRIPT)
    assert r["error"] is None
    assert [s["line"] for s in r["steps"]] == [4, 5, 6, 7, 8, 9, 10, 11, 12, 13]  # imports produce no step
    assert var(by["z = torch.zeros(5)"], "z")["shape"] == [5]
    assert var(by["c = a @ b"], "c")["shape"] == [2, 2]
    assert var(by["c = a @ b"], "c")["tensor"]["data"] == [3.0, 3.0, 12.0, 12.0]
    assert var(by["s = torch.sum(d, dim=1)"], "s")["shape"] == [2]
    assert var(by["r = a.reshape(3, 2)"], "r")["shape"] == [3, 2]
    assert by["c = a @ b"]["op"] == "matmul"
    assert by["d = c + torch.tensor([1., 2.])"]["op"] == "add"
    assert by["s = torch.sum(d, dim=1)"]["op"] == "sum"
    assert by["r = a.reshape(3, 2)"]["op"] == "reshape"
    assert by["z = torch.zeros(5)"]["op"] is None
    assert "Matrix product" in by["c = a @ b"]["explanation"] and "(2, 3)" in by["c = a @ b"]["explanation"]
    assert by["print(s)"]["output"] == "tensor([ 9., 27.])\n"
    assert r["stdout"] == "tensor([ 9., 27.])\n"


def test_statuses():
    r, by = run(SCRIPT)
    step = by["z = z + 1"]
    assert var(step, "z")["status"] == "changed"
    assert var(step, "a")["status"] == "same"
    assert step["vars"][0]["name"] == "z"  # new/changed first
    assert var(by["o = torch.ones(2, 3)"], "o")["status"] == "new"


def test_in_place_write_is_a_change():
    r, by = run("import torch\na = torch.zeros(2, 2)\na[0, 0] = 5\n")
    assert var(by["a[0, 0] = 5"], "a")["status"] == "changed"
    assert "in place" in by["a[0, 0] = 5"]["explanation"]


def test_expression_statement_shows_result():
    r, by = run("import torch\ntorch.eye(2)\n")
    v = var(by["torch.eye(2)"], "_")
    assert v["shape"] == [2, 2] and v["status"] == "new"


def test_error_mid_script_keeps_earlier_steps():
    r = execute("import torch\na = torch.ones(2)\nb = q + 1\nc = a * 2\n")
    assert len(r["steps"]) == 1
    assert r["error"] == {"line": 3, "message": "NameError: name 'q' is not defined"}


def test_library_error_has_line():
    r = execute("import torch\na = torch.ones(2, 3)\nb = torch.ones(2, 3)\nc = a @ b\n")
    assert r["error"]["line"] == 4 and r["error"]["message"].startswith("RuntimeError")


def test_syntax_error_reported():
    r = execute("import torch\na = (\n")
    assert r["steps"] == [] and r["error"]["message"].startswith("SyntaxError")


def test_large_tensor_sent_without_values():
    r, by = run("import torch\nx = torch.zeros(40, 40)\n")
    v = var(by["x = torch.zeros(40, 40)"], "x")
    assert v["shape"] == [40, 40] and v["tensor"] is None


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "from os import system",
        "import torch\nopen('/etc/passwd')",
        "__import__('os')",
        "x = ().__class__.__bases__",
        "import torch\ntorch.load('x')",
        "import torch\ntorch.save(torch.ones(1), 'x')",
        "import torch\nx = torch.hub",
        "for i in range(3):\n    pass",
        "while True:\n    pass",
        "f = lambda x: x",
        "def f():\n    pass",
        "import torch\nx = torch.ones(2)\ny = x._private",
        "getattr(1, 'real')",
        "eval('1')",
        "import torch\nx = torch.ones(2)\nx.storage()",
        "import torch\ntorch.set_default_device('cpu')",
        "with open('x') as f:\n    pass",
        "try:\n    pass\nexcept Exception:\n    pass",
        "import torch\nx = torch.ones(2)\nx.data = torch.zeros(2)",
        "x = [i for i in range(3)]",
        "del x",
        "import torch.utils",
        "from torch import load",
    ],
)
def test_unsafe_code_rejected(code):
    with pytest.raises(Rejected):
        validate(code)
    assert client.post("/api/execute", json={"code": code}).status_code == 400


def test_allowed_imports_and_requires_grad():
    validate("import torch\nimport torch.nn.functional as F\nfrom torch import tensor\nimport math\n")
    r = execute("import torch\nx = torch.ones(2)\nx.requires_grad = True\ny = (x * 3).sum()\ny.backward()\ng = x.grad\n")
    assert r["error"] is None
    assert var(r["steps"][-1], "g")["tensor"]["data"] == [3.0, 3.0]


def test_timeout():
    r = execute("import torch\nx = torch.ones(300, 300)\ny = x @ x\n", timeout=0.001)
    assert r["error"] and "Timed out" in r["error"]["message"]


def test_tensor_size_cap():
    r = execute("import torch\nx = torch.zeros(2001, 1000)\n")
    assert r["error"]["line"] == 2 and "limit" in r["error"]["message"]


def test_code_length_limit():
    with pytest.raises(Rejected):
        validate("x = 1\n" * 1000)


def test_api_contract():
    res = client.post("/api/execute", json={"backend": "torch", "code": "import torch\nz1 = torch.zeros(5)\n"})
    assert res.status_code == 200
    body = res.json()
    assert set(body) == {"steps", "error", "stdout"}
    step = body["steps"][0]
    assert set(step) == {"index", "line", "endLine", "source", "explanation", "op", "vars", "output"}
    v = step["vars"][0]
    assert set(v) == {"name", "status", "kind", "tensor", "shape", "dtype", "repr"}
    assert v["tensor"]["id"] == "v0" and v["tensor"]["role"] == "output" and v["tensor"]["shape"] == [5]
    assert client.post("/api/execute", json={"backend": "numpy", "code": "x = 1"}).status_code == 400
