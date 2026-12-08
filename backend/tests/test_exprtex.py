from flowviz.backends import get_backends
from flowviz.exprtex import tex, tokens

torch_backend = get_backends()["torch"]


def node(op, k="o0", flat=0, inputs=None, params=None):
    r = torch_backend.run(op, inputs or {}, params or {})
    return r["explain"]["items"][k][flat], r["tensors"]


def test_matmul_stages():
    n, ts = node("matmul", flat=3)  # out[1,1] of arange (3,4) @ (4,2)
    assert tex(n, "sym", ts).startswith("a_{10} \\cdot b_{01} + a_{11} \\cdot b_{11}")
    assert "4 \\cdot 1" in tex(n, "num", ts)
    assert tex(n, "partial", ts) == "4 + 15 + 30 + 49"


def test_tokens_align_between_sym_and_num():
    n, ts = node("matmul", flat=3)
    sym, num = tokens(n, "sym", ts), tokens(n, "num", ts)
    assert len(sym) == len(num)
    assert [(t.term, t.tid, t.flat) for t in sym] == [(t.term, t.tid, t.flat) for t in num]
    assert sym[0].tid == "i0" and sym[0].flat == 4 and sym[0].term == 0


def test_partial_has_one_token_per_term():
    n, ts = node("matmul", flat=3)
    part = tokens(n, "partial", ts)
    assert [t.tex for t in part if t.term is not None] == ["4", "15", "30", "49"]


def test_long_sum_is_truncated_and_squeezed():
    n, ts = node("conv2d")  # 9 window terms; x is (1,1,5,5) -> x_{00}
    s = tex(n, "sym", ts)
    assert "\\cdots" in s and s.startswith("x_{00} \\cdot w_{00}")


def test_copy_and_negative_numbers():
    n, ts = node("reshape", flat=7)
    assert tex(n, "sym", ts) == "x_{13}" and tex(n, "num", ts) == "7"
    n, ts = node("sub", inputs={"x": {"values": [[-2.0]], "shape": [1, 1]}, "y": {"shape": [1, 1]}})
    assert tex(n, "num", ts) == "(-2) - 1"


def test_atomic_tokens_are_balanced():
    for op in ["exp", "pow", "norm", "softmax", "layer_norm", "sigmoid"]:
        n, ts = node(op)
        for mode in ("sym", "num", "partial"):
            for t in tokens(n, mode, ts):
                assert t.tex.count("{") == t.tex.count("}"), (op, mode, t.tex)
