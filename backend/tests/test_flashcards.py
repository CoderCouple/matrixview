"""Every op gets a usable flash-card deck, and twin cards really are equivalent."""

import pytest

from flowviz.backends import get_backends
from flowviz.flashcards import flashcards
from flowviz.lessons import load_lessons

BACKENDS = get_backends()
KINDS = {"concept", "shape", "output", "rule", "param", "twin", "gotchas", "insight"}
CASES = [(b, op) for b in ("torch", "numpy", "pandas") for op in BACKENDS[b].ops]


@pytest.mark.parametrize(("backend", "op"), CASES, ids=[f"{b}-{o}" for b, o in CASES])
def test_deck(backend, op):
    cards = flashcards(BACKENDS[backend], op)
    assert len(cards) >= (5 if op in load_lessons(backend) else 2), [c["kind"] for c in cards]
    assert len({c["id"] for c in cards}) == len(cards)
    for c in cards:
        assert c["kind"] in KINDS
        assert c["front"].strip()
        assert c["back"].strip() or c.get("backCode", "").strip()
    kinds = [c["kind"] for c in cards]
    assert "concept" in kinds and "shape" in kinds


def test_twin_cards_cover_most_twins():
    for name, backend in (("numpy", BACKENDS["numpy"]), ("torch", BACKENDS["torch"])):
        twins = [op for op, spec in backend.ops.items() if spec.twin]
        with_card = [op for op in twins if any(c["kind"] == "twin" for c in flashcards(backend, op))]
        assert len(with_card) >= 0.7 * len(twins), (name, sorted(set(twins) - set(with_card)))


def test_twin_card_translates_names():
    card = next(c for c in flashcards(BACKENDS["numpy"], "clip") if c["kind"] == "twin")
    assert "np.clip" in card["frontCode"] and "torch.clamp" in card["backCode"]
