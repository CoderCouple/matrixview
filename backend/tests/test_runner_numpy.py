"""The code runner with NumPy: steps, memory (views share a block), op animations, sandbox."""

import pytest

from flowviz.runner import Rejected, execute, validate


def run(code):
    r = execute(code, lib="numpy")
    assert r["error"] is None, r["error"]
    return r


def step_at(r, line):
    return [s for s in r["steps"] if s["line"] == line][-1]


def var(step, name):
    return next(v for v in step["vars"] if v["name"] == name)


def test_steps_shapes_values_and_ops():
    r = run("import numpy as np\nx = np.arange(6.).reshape(2, 3)\ny = x * 2\ns = np.sum(y, axis=1)\nt = s.sum()\n")
    assert var(step_at(r, 2), "x")["shape"] == [2, 3]
    assert var(step_at(r, 3), "y")["tensor"]["data"] == [0.0, 2.0, 4.0, 6.0, 8.0, 10.0]
    assert step_at(r, 3)["op"] == "multiply"
    assert step_at(r, 4)["op"] == "sum"
    assert var(step_at(r, 4), "s")["dtype"] == "float64"
    t = var(step_at(r, 5), "t")  # a NumPy scalar shows as a value
    assert t["kind"] == "value" and "30" in t["repr"]
    assert "numpy.sum" in step_at(r, 4)["explanation"] and "Sum of array elements" in step_at(r, 4)["explanation"]


def test_views_share_one_block_and_copies_do_not():
    r = run("import numpy as np\na = np.zeros((2, 3))\nv = a.T\nr = a.reshape(3, 2)\nc = a.copy()\nv[0, 0] = 5\n")
    mem = step_at(r, 5)["memory"]
    by = {o["names"][0]: o for o in mem["objects"]}
    assert by["v"]["storage"] == by["a"]["storage"] == by["r"]["storage"]
    assert by["c"]["storage"] != by["a"]["storage"]
    assert by["v"]["isView"] and by["r"]["isView"] and not by["c"]["isView"]
    assert by["v"]["strides"] == [1, 3]  # transposed view, in elements
    assert mem["storages"] == 2 and mem["totalBytes"] == 2 * 6 * 8
    after = step_at(r, 6)["memory"]
    mutated = {o["names"][0] for o in after["objects"] if o["oid"] in after["mutated"]}
    assert {"a", "v", "r"} <= mutated and "c" not in mutated  # one write, every view sees it


def test_slice_offset():
    r = run("import numpy as np\na = np.arange(10.)\nb = a[3:7]\n")
    by = {o["names"][0]: o for o in step_at(r, 3)["memory"]["objects"]}
    assert by["b"]["offset"] == 3 and by["b"]["storage"] == by["a"]["storage"]


def test_operator_and_method_animations():
    r = run(
        "import numpy as np\na = np.arange(6.).reshape(2, 3)\nb = np.ones((3, 2))\n"
        "c = a @ b\nd = a + 1\ne = a.T\nm = a.max(axis=0)\nf = np.concatenate([a, a], axis=0)\n"
    )
    assert step_at(r, 4)["animation"]["op"] == "matmul"
    assert step_at(r, 5)["animation"]["op"] == "add"
    assert step_at(r, 6)["animation"]["op"] == "transpose"
    assert step_at(r, 7)["opCall"]["op"] == "max" and step_at(r, 7)["opCall"]["params"]["axis"] == 0
    assert step_at(r, 8)["animation"]["op"] == "concatenate"


def test_scalar_reduction_animates():
    r = run("import numpy as np\nx = np.arange(6.)\ns = np.sum(x)\n")
    assert step_at(r, 3)["animation"]["op"] == "sum"


def test_user_random_stream_is_not_disturbed_by_animation():
    plain = run("import numpy as np\na = np.random.rand(3)\nb = np.random.rand(3)\n")
    with_op = run("import numpy as np\na = np.random.rand(3)\nc = a + 1\nb = np.random.rand(3)\n")
    assert var(step_at(plain, 3), "b")["tensor"]["data"] == var(step_at(with_op, 4), "b")["tensor"]["data"]


def test_loops_and_functions():
    r = run("import numpy as np\ndef norm(v):\n    return v / np.linalg.norm(v)\nacc = np.zeros(2)\nfor i in range(2):\n    acc = acc + norm(np.ones(2))\n")
    assert any(s["explanation"].startswith("Call norm") for s in r["steps"])
    assert var(r["steps"][-1], "acc")["shape"] == [2]


@pytest.mark.parametrize(
    "code",
    [
        "import os",
        "import torch",  # the NumPy track only imports numpy and math
        "import numpy as np\nnp.load('x.npy')",
        "import numpy as np\nnp.save('x', np.ones(2))",
        "import numpy as np\nnp.loadtxt('/etc/passwd')",
        "import numpy as np\nnp.genfromtxt('/etc/passwd')",
        "import numpy as np\nnp.fromfile('/etc/passwd')",
        "import numpy as np\nnp.ones(2).tofile('x')",
        "import numpy as np\nnp.memmap('x')",
        "import numpy as np\nnp.ones(2).ctypes",
        "import numpy as np\nnp.ctypeslib",
        "import numpy as np\nnp.lib.format",
        "import numpy as np\nnp.core",
        "import numpy as np\nnp.ones(2).dumps()",
        "import numpy as np\nnp.ma.load",
        "import numpy as np\nnp.ones(2).__array_interface__",
        "from numpy import load",
        "from numpy.lib import format",
    ],
)
def test_unsafe_numpy_rejected(code):
    with pytest.raises(Rejected):
        validate(code, "numpy")


def test_numpy_error_is_reported_with_line():
    r = execute("import numpy as np\na = np.ones((2, 3))\nb = np.ones((4, 5))\nc = a @ b\n", lib="numpy")
    assert r["error"]["line"] == 4 and "ValueError" in r["error"]["message"]
