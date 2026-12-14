"""Visit counting: hits are stored anonymously, stats need the token."""

from fastapi.testclient import TestClient


def test_hits_and_stats(tmp_path, monkeypatch):
    monkeypatch.setenv("STATS_DB", str(tmp_path / "stats.db"))
    monkeypatch.setenv("STATS_TOKEN", "secret-token-123")
    from flowviz.server import app

    c = TestClient(app)
    assert c.post("/api/hit", json={"p": "/pytorch/gotchas?x=1", "v": "visitorAAA", "r": "www.youtube.com"}).status_code == 204
    c.post("/api/hit", json={"p": "/numpy", "v": "visitorBBB", "r": "matrixview-puce.vercel.app"})
    c.post("/api/hit", json={"p": "/pytorch/playground", "v": "visitorAAA", "e": "run"})
    c.post("/api/hit", json={"p": "/x", "v": "bad id!!", "e": "view"})  # ignored: not a valid id
    c.post("/api/hit", json={"p": "/x", "v": "visitorCCC", "e": "nope"})  # ignored: unknown event
    assert c.get("/api/stats").status_code == 403
    assert c.get("/api/stats", headers={"X-Stats-Token": "wrong"}).status_code == 403
    s = c.get("/api/stats", headers={"X-Stats-Token": "secret-token-123"}).json()
    assert s["visitors"] == 2 and s["views"] == 2
    assert s["pages"][0]["path"] in ("/pytorch/gotchas", "/numpy")  # query strings dropped
    assert s["referrers"] == [{"site": "youtube.com", "visitors": 1}]  # our own site isn't a referrer
    assert s["events"] == {"run": 1}


def test_no_volume_no_storage(monkeypatch):
    monkeypatch.delenv("STATS_DB", raising=False)
    from flowviz import stats

    monkeypatch.setattr(stats, "db_path", lambda: None)
    from flowviz.server import app

    assert TestClient(app).post("/api/hit", json={"p": "/", "v": "visitorAAA"}).status_code == 204
