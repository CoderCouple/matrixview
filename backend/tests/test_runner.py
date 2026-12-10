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
    assert by["z = torch.zeros(5)"]["op"] == "zeros"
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
        "import torch\nx = torch.ones(2)\ny = x._private",
        "getattr(1, 'real')",
        "eval('1')",
        "import torch\nx = torch.ones(2)\nx.storage()",
        "import torch\ntorch.set_default_device('cpu')",
        "with open('x') as f:\n    pass",
        "try:\n    pass\nexcept Exception:\n    pass",
        "import torch\nx = torch.ones(2)\nx.data = torch.zeros(2)",
        "del x",
        "import torch.utils",
        "from torch import load",
        # unsafe code is still rejected inside loops, defs, comprehensions and lambdas
        "for i in range(2):\n    x = open('f')",
        "def f(x):\n    return x.__class__",
        "def _hidden():\n    pass",
        "def f(_x):\n    return 1",
        "while True:\n    import os",
        "y = [getattr(i, 'real') for i in range(3)]",
        "g = lambda t: t.storage()",
        "async def f():\n    pass",
        "def f():\n    global x",
        "def f():\n    yield 1",
        "@print\ndef f():\n    pass",
        "import torch\nfor i in range(2):\n    torch.save(i, 'x')",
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
    assert set(step) == {
        "index", "line", "endLine", "source", "explanation", "op", "vars", "output", "memory", "frames", "animation", "opCall",
    }
    assert step["frames"] == [{"name": "<module>", "line": 2, "vars": step["vars"]}]
    m = step["memory"]
    assert set(m) == {"objects", "created", "freed", "mutated", "sources", "totalBytes", "storages"}
    assert set(m["objects"][0]) == {
        "oid", "storage", "shape", "dtype", "strides", "offset", "bytes", "storageBytes", "isView", "names", "tensor",
        "preview", "kind",
    }
    assert m["objects"][0]["kind"] == "tensor"
    assert m["objects"][0]["tensor"]["id"] == "t1" and m["totalBytes"] == 20 and m["storages"] == 1
    v = step["vars"][0]
    assert set(v) == {"name", "status", "kind", "tensor", "shape", "dtype", "repr"}
    assert v["tensor"]["id"] == "v0" and v["tensor"]["role"] == "output" and v["tensor"]["shape"] == [5]
    # the runner supports torch, numpy and pandas; any other backend is rejected
    assert client.post("/api/execute", json={"backend": "jax", "code": "x = 1"}).status_code == 400


# ---- memory ("watching RAM") ---------------------------------------------------------------


def mem(code):
    r = execute(code)
    assert r["error"] is None, r["error"]
    return [s["memory"] for s in r["steps"]]


def obj(m, name):
    return next(o for o in m["objects"] if name in o["names"])


def test_reassignment_creates_new_object_and_frees_old():
    m = mem("import torch\nx = torch.zeros(2, 3)\nx = x + 1\n")
    first, second = obj(m[0], "x"), obj(m[1], "x")
    assert m[0]["created"] == [first["oid"]]
    assert second["oid"] != first["oid"]
    assert m[1]["created"] == [second["oid"]]
    assert m[1]["freed"] == [{"oid": first["oid"], "names": ["x"], "shape": [2, 3], "bytes": 24}]
    assert m[1]["sources"] == {second["oid"]: [first["oid"]]}
    assert m[1]["mutated"] == []


def test_in_place_ops_keep_the_object():
    m = mem("import torch\nx = torch.zeros(2, 3)\nx += 1\nx.add_(1)\nx[0, 0] = 5\n")
    oid = obj(m[0], "x")["oid"]
    for step in m[1:]:
        assert obj(step, "x")["oid"] == oid
        assert step["mutated"] == [oid]
        assert step["created"] == [] and step["freed"] == []
        assert step["sources"] == {oid: [oid]}
    assert obj(m[-1], "x")["tensor"]["data"][0] == 5.0


def test_view_shares_storage():
    m = mem("import torch\nx = torch.arange(6.).reshape(2, 3)\ny = x.view(6)\nt = x.t()\nz = x.clone()\n")
    last = m[-1]
    x, y, t, z = (obj(last, n) for n in "xytz")
    assert y["storage"] == x["storage"] == t["storage"]
    assert y["isView"] and t["isView"]
    assert t["strides"] == [1, 3]
    assert z["storage"] != x["storage"] and not z["isView"]
    assert last["storages"] == 2
    assert last["totalBytes"] == 24 + 24  # x's storage counted once for x, y, t
    assert y["bytes"] == 24 and y["storageBytes"] == 24


def test_mutating_a_view_mutates_its_base():
    m = mem("import torch\nx = torch.zeros(2, 3)\nrow = x[0]\nrow[1] = 7\n")
    x_oid, row_oid = obj(m[-1], "x")["oid"], obj(m[-1], "row")["oid"]
    assert set(m[-1]["mutated"]) == {x_oid, row_oid}
    assert obj(m[1], "row")["offset"] == 0 and obj(m[1], "row")["isView"]


def test_aliases_are_one_object():
    m = mem("import torch\na = torch.ones(3)\nb = a\n")
    assert len(m[1]["objects"]) == 1
    assert m[1]["objects"][0]["names"] == ["a", "b"]
    assert m[1]["created"] == [] and m[1]["mutated"] == []


def test_sources_for_matmul():
    m = mem("import torch\nx = torch.ones(2, 3)\nw = torch.ones(3, 4)\nh = x @ w\n")
    h = obj(m[2], "h")
    assert m[2]["created"] == [h["oid"]]
    assert m[2]["sources"] == {h["oid"]: [obj(m[2], "x")["oid"], obj(m[2], "w")["oid"]]}


def test_lists_of_tensors_are_tracked():
    m = mem("import torch\nx = torch.arange(6.)\nparts = torch.chunk(x, 3)\n")
    names = [o["names"][0] for o in m[1]["objects"]]
    assert names == ["x", "parts[0]", "parts[1]", "parts[2]"]
    assert all(o["storage"] == obj(m[1], "x")["storage"] for o in m[1]["objects"])
    assert obj(m[1], "parts[2]")["offset"] == 4


def test_ids_stable_and_objects_in_first_seen_order():
    m = mem("import torch\na = torch.ones(1)\nb = torch.ones(2)\nc = torch.ones(3)\n")
    assert [o["oid"] for o in m[-1]["objects"]] == ["t1", "t2", "t3"]
    assert [o["storage"] for o in m[-1]["objects"]] == ["s1", "s2", "s3"]
    assert obj(m[-1], "a")["tensor"]["id"] == "t1"



# ---- line-by-line tracing ---------------------------------------------------------------


def test_for_loop_one_step_per_iteration():
    r = execute("import torch\nx = torch.arange(3.)\nacc = torch.zeros(1)\nfor i in range(3):\n    acc = acc + x[i]\nprint(acc)\n")
    assert r["error"] is None
    lines = [s["line"] for s in r["steps"]]
    assert lines == [2, 3, 4, 5, 4, 5, 4, 5, 4, 6]
    loop_heads = [s for s in r["steps"] if s["line"] == 4]
    assert [s["explanation"] for s in loop_heads[:3]] == ["Loop: i = 0.", "Loop: i = 1.", "Loop: i = 2."]
    assert loop_heads[-1]["explanation"].startswith("Loop finished")
    bodies = [s for s in r["steps"] if s["line"] == 5]
    oids = []
    for s in bodies:
        m = s["memory"]
        acc = next(o for o in m["objects"] if "acc" in o["names"])
        assert m["created"] == [acc["oid"]]
        assert len(m["freed"]) == 1 and m["freed"][0]["names"] == ["acc"]
        assert m["freed"][0]["oid"] in m["sources"][acc["oid"]]  # read the old acc (and x)
        oids.append(acc["oid"])
    assert len(set(oids)) == 3  # a new object every iteration
    assert next(v for v in bodies[-1]["vars"] if v["name"] == "acc")["tensor"]["data"] == [3.0]


def test_in_place_in_a_loop_is_mutation():
    r = execute("import torch\nacc = torch.zeros(2)\nfor i in range(3):\n    acc.add_(1)\n")
    assert r["error"] is None
    bodies = [s for s in r["steps"] if s["line"] == 4]
    assert len(bodies) == 3
    oid = bodies[0]["memory"]["mutated"][0]
    for s in bodies:
        assert s["memory"]["mutated"] == [oid] and s["memory"]["created"] == [] and s["memory"]["freed"] == []
    assert s["memory"]["sources"] == {oid: [oid]}


def test_function_called_twice_has_frames_and_returns():
    code = "import torch\ndef double(t):\n    y = t * 2\n    return y\na = double(torch.ones(2))\nb = double(a)\n"
    r = execute(code)
    assert r["error"] is None
    kinds = [(s["line"], s["explanation"].split()[0]) for s in r["steps"]]
    assert kinds[0] == (2, "Define")
    calls = [s for s in r["steps"] if s["explanation"].startswith("Call double")]
    returns = [s for s in r["steps"] if s["explanation"].startswith("Return")]
    assert len(calls) == 2 and len(returns) == 2
    inner = next(s for s in r["steps"] if s["line"] == 3)
    assert [f["name"] for f in inner["frames"]] == ["<module>", "double"]
    assert {v["name"] for v in inner["vars"]} == {"t", "y"}  # top-level vars = innermost frame
    assert "double:y" in [n for o in inner["memory"]["objects"] for n in o["names"]]
    ret = returns[0]
    assert ret["frames"][-1]["name"] == "double"
    assert any(v["name"] == "return" for v in ret["vars"])
    after = next(s for s in r["steps"] if s["line"] == 5 and s["explanation"].startswith("Calls double"))
    assert [f["name"] for f in after["frames"]] == ["<module>"]
    assert any(v["name"] == "a" for v in after["vars"])
    # the function's local y is freed once the call has returned and a holds the result
    assert all("double:" not in n for o in after["memory"]["objects"] for n in o["names"])


def test_while_loop_hits_step_cap():
    r = execute("i = 0\nwhile True:\n    i = i + 1\n")
    assert r["error"]["message"] == "Stopped after 400 steps — reduce loop sizes."
    assert len(r["steps"]) == 400


def test_comprehension_and_lambda():
    r = execute("import torch\nxs = [torch.ones(2) * i for i in range(3)]\nsq = lambda t: t * t\ny = sq(xs[2])\ntotal = sum(v.sum() for v in xs)\n")
    assert r["error"] is None
    assert [s["line"] for s in r["steps"]] == [2, 3, 4, 5]  # one step per line, not per iteration
    m = r["steps"][0]["memory"]
    assert [o["names"] for o in m["objects"]] == [["xs[0]"], ["xs[1]"], ["xs[2]"]]
    y = next(v for v in r["steps"][2]["vars"] if v["name"] == "y")
    assert y["tensor"]["data"] == [4.0, 4.0]


def test_if_else_conditions():
    r = execute("x = 5\nif x > 3:\n    y = 1\nelse:\n    y = 2\nif x > 10:\n    z = 1\n")
    heads = {s["line"]: s["explanation"] for s in r["steps"] if s["line"] in (2, 6)}
    assert heads[2] == "Condition is True." and heads[6] == "Condition is False."


def test_recursion_limit():
    r = execute("def f(n):\n    return f(n + 1)\nf(0)\n")
    assert r["error"] is not None


def test_argument_aliases_caller_tensor():
    code = "import torch\ndef double(t):\n    return t * 2\na = torch.ones(2)\nb = double(a)\n"
    r = execute(code)
    call = next(s for s in r["steps"] if s["explanation"].startswith("Call double"))
    shared = next(o for o in call["memory"]["objects"] if "a" in o["names"])
    assert shared["names"] == ["a", "double:t"]


def test_big_tensor_gets_heatmap_preview():
    import base64

    from flowviz.runner import execute

    r = execute("import torch\nx = torch.arange(32 * 784.).reshape(32, 784)\ny = torch.zeros(4, 600, 700)")
    objs = {o["names"][0]: o for o in r["steps"][-1]["memory"]["objects"]}
    px = objs["x"]["preview"]
    assert objs["x"]["tensor"] is None
    assert (px["rows"], px["cols"], px["colStep"]) == (32, 196, 4)  # 784 sampled every 4th column
    assert len(base64.b64decode(px["data"])) == 32 * 196
    assert px["min"] == 0 and px["max"] == 32 * 784 - 1
    py = objs["y"]["preview"]
    assert py["tileRows"] == 600 and py["rows"] <= 256 and py["cols"] <= 256


def test_small_tensor_has_values_not_preview():
    from flowviz.runner import execute

    r = execute("import torch\nx = torch.ones(2, 3)")
    o = r["steps"][-1]["memory"]["objects"][0]
    assert o["tensor"] is not None and o["preview"] is None


# ---- per-step op animation ------------------------------------------------------------------


def step_at(r, line):
    return [s for s in r["steps"] if s["line"] == line][-1]


def anim_inputs(anim):
    return {t["name"]: t for t in anim["tensors"] if t["role"] == "input"}


def test_matmul_animation_uses_user_values():
    r = execute("import torch\nx = torch.arange(6.).reshape(2, 3)\nw = torch.ones(3, 2) * 2\nh = x @ w\n")
    s = step_at(r, 4)
    assert s["animation"]["op"] == "matmul"
    ins = anim_inputs(s["animation"])
    assert ins["a"]["data"] == [0.0, 1.0, 2.0, 3.0, 4.0, 5.0] and ins["b"]["data"] == [2.0] * 6
    assert s["opCall"] == {"op": "matmul", "inputs": {"a": "x", "b": "w"}, "params": {}}
    assert s["animation"]["explain"]["items"]["o0"][0] is not None
    # an operand that is itself a call (torch.ones(3, 2) * 2) is ambiguous -> no animation
    assert step_at(r, 3)["animation"] is None


def test_scalar_operand_becomes_0d_tensor():
    r = execute("import torch\nw = torch.ones(2, 2)\nv = w * 2\n")
    s = step_at(r, 3)
    assert s["animation"]["op"] == "mul" and s["opCall"]["inputs"] == {"x": "w", "y": "2"}
    assert anim_inputs(s["animation"])["y"]["shape"] == []


def test_transpose_forms():
    r = execute("import torch\nx = torch.arange(6.).reshape(2, 3)\ny = x.T\nz = x.t()\nq = torch.transpose(x, 0, 1)\n")
    for line in (3, 4, 5):
        s = step_at(r, line)
        assert s["animation"]["op"] == "transpose", line
        assert s["opCall"]["params"] == {"dim0": 0, "dim1": 1}
        assert s["opCall"]["inputs"] == {"x": "x"}


def test_sum_with_dim_and_without():
    r = execute("import torch\nx = torch.arange(6.).reshape(2, 3)\ns = x.sum(dim=1)\nt = x.sum()\nu = torch.sum(x, 0)\nm = x.mean(axis=0, keepdims=True)\n")
    assert step_at(r, 3)["opCall"]["params"] == {"dim": 1}
    assert step_at(r, 3)["animation"]["op"] == "sum"
    assert step_at(r, 4)["opCall"]["params"]["dim"] is None  # torch's default: all elements
    assert step_at(r, 4)["animation"]["tensors"][-1]["shape"] == []
    assert step_at(r, 5)["opCall"]["params"]["dim"] == 0
    assert step_at(r, 6)["opCall"]["params"] == {"dim": 0, "keepdim": True}


def test_broadcast_mul():
    r = execute("import torch\na = torch.arange(3.).reshape(3, 1)\nb = torch.arange(4.).reshape(1, 4)\nz = a * b\n")
    s = step_at(r, 4)
    assert s["animation"]["op"] == "mul"
    assert [t["shape"] for t in s["animation"]["tensors"]] == [[3, 1], [1, 4], [3, 4]]
    assert len(s["animation"]["edges"]) == 24


def test_view_maps_to_reshape():
    r = execute("import torch\nx = torch.arange(6.)\ny = x.view(3, 2)\nz = x.reshape((2, 3))\n")
    assert step_at(r, 3)["opCall"] == {"op": "reshape", "inputs": {"x": "x"}, "params": {"shape": [3, 2]}}
    assert step_at(r, 4)["opCall"]["params"] == {"shape": [2, 3]}


def test_no_animation_when_too_big_or_unmapped():
    r = execute("import torch\nbig = torch.ones(30, 30)\ns = big.sum(dim=0)\nz = torch.arange(3).flip(0)\nn = 5\n")
    assert step_at(r, 3)["animation"] is None and step_at(r, 3)["opCall"] is None
    assert step_at(r, 4)["animation"] is None
    assert step_at(r, 5)["animation"] is None


def test_animation_inside_loop_and_inplace():
    r = execute("import torch\nx = torch.ones(2, 2)\nacc = torch.zeros(2, 2)\nfor i in range(2):\n    acc = acc + x\nacc += x\n")
    bodies = [s for s in r["steps"] if s["line"] == 5]
    assert len(bodies) == 2 and all(s["animation"]["op"] == "add" for s in bodies)
    first = anim_inputs(bodies[0]["animation"])["x"]["data"], anim_inputs(bodies[1]["animation"])["x"]["data"]
    assert first[0] == [0.0] * 4 and first[1] == [1.0] * 4  # each iteration uses that iteration's acc
    aug = step_at(r, 6)
    assert aug["animation"]["op"] == "add" and aug["opCall"]["inputs"] == {"x": "acc", "y": "x"}


def test_mismatch_with_catalog_defaults_gives_no_animation():
    # torch.max(x) with no dim returns a scalar; the catalog's max needs a dim -> no misleading animation
    r = execute("import torch\nx = torch.arange(6.).reshape(2, 3)\nm = torch.max(x)\nv = torch.max(x, dim=1)\n")
    assert step_at(r, 3)["animation"] is None
    assert step_at(r, 4)["animation"]["op"] == "max"


def test_softmax_relu_and_cat():
    r = execute("import torch\nimport torch.nn.functional as F\nx = torch.randn(2, 3)\np = F.softmax(x, dim=1)\nq = torch.relu(x)\nc = torch.cat([x, x], dim=0)\n")
    assert step_at(r, 4)["animation"]["op"] == "softmax"
    assert step_at(r, 5)["animation"]["op"] == "relu"
    assert step_at(r, 6)["opCall"]["inputs"] == {"a": "x", "b": "x"} and step_at(r, 6)["animation"]["op"] == "cat"


def test_animation_does_not_disturb_user_rng():
    plain = execute("import torch\na = torch.randn(3)\nb = torch.randn(3)\n")
    with_anim = execute("import torch\na = torch.randn(3)\nc = a * 2\nb = torch.randn(3)\n")
    b1 = next(v for v in plain["steps"][-1]["vars"] if v["name"] == "b")["tensor"]["data"]
    b2 = next(v for v in with_anim["steps"][-1]["vars"] if v["name"] == "b")["tensor"]["data"]
    assert b1 == b2
