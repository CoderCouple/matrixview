from flowviz.backends import get_backends
from flowviz.exprtext import calculation_lines, fmt_num, running_value, terms_of, to_text

torch_backend = get_backends()["torch"]


def test_matmul_caption_matches_math_card():
    r = torch_backend.run("matmul", {}, {})
    node = r["explain"]["items"]["o0"][3]  # out[1, 1]
    t = r["tensors"]
    assert to_text(node, "sym", t) == "a[1, 0] · b[0, 1] + a[1, 1] · b[1, 1] + a[1, 2] · b[2, 1] + a[1, 3] · b[3, 1]"
    assert to_text(node, "num", t) == "4 · 1 + 5 · 3 + 6 · 5 + 7 · 7"
    assert to_text(node, "partial", t) == "4 + 15 + 30 + 49"
    assert calculation_lines(node, "out[1, 1]", "98", t) == [
        "out[1, 1] = a[1, 0] · b[0, 1] + a[1, 1] · b[1, 1] + a[1, 2] · b[2, 1] + a[1, 3] · b[3, 1]",
        "= 4 · 1 + 5 · 3 + 6 · 5 + 7 · 7",
        "= 4 + 15 + 30 + 49",
        "= 98",
    ]
    assert len(terms_of(node)) == 4
    assert running_value(node, 1) == 19


def test_copy_and_numbers():
    r = torch_backend.run("reshape", {}, {})
    node = r["explain"]["items"]["o0"][7]
    assert calculation_lines(node, "out[1, 1]", "7", r["tensors"]) == ["out[1, 1] = x[1, 3]", "= 7"]
    assert fmt_num(-0.5) == "−0.5"
    assert fmt_num(1.8964) == "1.896"
    assert fmt_num(3.0) == "3"
    assert fmt_num(True) == "True"
