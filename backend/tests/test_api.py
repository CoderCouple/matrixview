from fastapi.testclient import TestClient

from flowviz.server import app

client = TestClient(app)


def test_backends():
    r = client.get("/api/backends")
    assert r.status_code == 200
    assert r.json()[0]["name"] == "torch"


def test_ops_catalog():
    ops = client.get("/api/backends/torch/ops").json()
    matmul = next(o for o in ops if o["name"] == "matmul")
    assert matmul["category"] == "Linear algebra"
    assert [i["name"] for i in matmul["inputs"]] == ["a", "b"]


def test_run_ok():
    r = client.post("/api/run", json={"backend": "torch", "op": "sum", "params": {"dim": 0}})
    assert r.status_code == 200
    assert r.json()["tensors"][-1]["shape"] == [4]


def test_run_errors():
    assert client.post("/api/run", json={"backend": "nope", "op": "sum"}).status_code == 404
    r = client.post("/api/run", json={"backend": "torch", "op": "matmul", "inputs": {"a": {"shape": [2, 9]}}})
    assert r.status_code == 400 and "RuntimeError" in r.json()["detail"]
