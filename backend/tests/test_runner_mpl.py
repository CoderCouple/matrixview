"""The code runner with matplotlib: the figure after every step, Animate-this, and the sandbox."""

import pytest

from flowviz.runner import Rejected, execute, validate

HEAD = "import matplotlib.pyplot as plt\nimport numpy as np\n"


def run(code):
    r = execute(HEAD + code, lib="mpl")
    assert r["error"] is None, r["error"]
    return r


def step_at(r, line):
    return [s for s in r["steps"] if s["line"] == line][-1]


def fig_of(step, num=1):
    return next(f for f in step["figures"] if f["num"] == num)


def test_figure_after_every_step_rerendered_only_when_changed():
    r = run("h = np.array([3, 7, 2, 5, 4])\nfig, ax = plt.subplots()\nax.bar(np.arange(5), h)\nn = 1 + 1\nax.set_title('Units')\n")
    assert step_at(r, 3)["figures"] == []  # no figure before plt.subplots
    assert len(fig_of(step_at(r, 4))["figure"]["marks"]) == 0
    bars = fig_of(step_at(r, 5))
    assert not bars["same"] and [m["value"] for m in bars["figure"]["marks"]] == [3, 7, 2, 5, 4]
    assert fig_of(step_at(r, 6))["same"]  # n = 1 + 1 doesn't touch the figure
    titled = fig_of(step_at(r, 7))
    assert not titled["same"] and titled["figure"]["axes"][0]["title"] == "Units"


def test_two_figures_and_closing():
    r = run("f1 = plt.figure()\nf2 = plt.figure()\nplt.close(f1)\n")
    assert [f["num"] for f in step_at(r, 4)["figures"]] == [1, 2]
    assert [f["num"] for f in step_at(r, 5)["figures"]] == [2]


def test_ax_calls_animate_through_the_catalog():
    r = run("x = np.array([0.5, 1.0, 1.0, 2.0, 2.5, 3.0])\nfig, ax = plt.subplots()\nax.hist(x, bins=3)\n"
            "h = np.array([2, 4, 1])\nax.bar(np.arange(3), h)\n")
    hist = step_at(r, 5)
    assert hist["opCall"]["op"] == "hist" and hist["opCall"]["params"] == {"bins": 3}
    assert hist["animation"]["tensors"][-1]["kind"] == "figure"


def test_bar_at_other_x_positions_is_not_forced_onto_the_catalog():
    r = run("h = np.array([2, 4, 1])\nfig, ax = plt.subplots()\nax.bar(np.array([5, 9, 11]), h)\n")
    assert step_at(r, 5)["opCall"] is None


def test_matplotlib_setters_are_allowed():
    run("fig, ax = plt.subplots()\nax.plot(np.arange(4))\nax.set_xlim(0, 10)\nax.set_xlabel('x')\nfig.set_size_inches(4, 3)\n")


@pytest.mark.parametrize("line", [
    "fig.savefig('/tmp/x.png')", "plt.savefig('/tmp/x.png')", "fig.canvas.print_figure('/tmp/x.png')",
    "import matplotlib\nmatplotlib.use('TkAgg')", "plt.rcParams['savefig.directory'] = '/tmp'", "plt.rc('font', size=99)",
    "plt.style.use('/etc/passwd')", "plt.imread('/etc/hosts')", "plt.get_current_fig_manager().canvas",
    "import matplotlib\nmatplotlib.font_manager", "plt.colormaps.register(None)", "plt.switch_backend('agg')",
    "fig.__class__", "plt.xkcd()", "plt.ion()",
])
def test_unsafe_matplotlib_rejected(line):
    with pytest.raises(Rejected):
        validate(HEAD + "fig, ax = plt.subplots()\n" + line + "\n", "mpl")


def test_usetex_cannot_start_a_subprocess(tmp_path):
    r = execute(HEAD + "fig, ax = plt.subplots()\nax.text(0.5, 0.5, 'x', usetex=True)\n", lib="mpl")
    assert r["error"] is not None  # rendering needs a latex subprocess, which the audit hook refuses


def test_figure_limits():
    r = execute(HEAD + "figs = [plt.figure() for i in range(5)]\n", lib="mpl")
    assert r["error"] and "at most 4 figures" in r["error"]["message"]
    r = execute(HEAD + "fig = plt.figure(figsize=(40, 40), dpi=100)\n", lib="mpl")
    assert r["error"] and "px" in r["error"]["message"]


def test_execute_endpoint_accepts_mpl():
    from fastapi.testclient import TestClient

    from flowviz.server import app

    client = TestClient(app)
    res = client.post("/api/execute", json={"backend": "mpl", "code": HEAD + "fig, ax = plt.subplots()\nax.plot(np.arange(3))\n"})
    assert res.status_code == 200 and res.json()["error"] is None
    assert any(s.get("figures") for s in res.json()["steps"])
    bad = client.post("/api/execute", json={"backend": "mpl", "code": HEAD + "plt.savefig('x.png')\n"})
    assert bad.status_code == 400
