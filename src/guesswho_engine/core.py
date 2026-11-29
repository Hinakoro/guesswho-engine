from __future__ import annotations

import base64
import json
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Character:
    """One card on the board. `attrs` maps attribute names to values,
    e.g. {"hat": True, "hair": "black", "glasses": False}."""
    name: str
    attrs: dict = field(default_factory=dict)


class Board:
    """A board of characters with one secretly chosen target.

    The secret is never included in encode_board() output, so a
    shared board cannot leak the answer.
    """

    def __init__(self, characters: list[Character], secret: str | None = None):
        names = [c.name for c in characters]
        if len(names) != len(set(names)):
            raise ValueError("character names must be unique")
        if secret is not None and secret not in names:
            raise ValueError("secret must be one of the characters")
        self._characters = {c.name: c for c in characters}
        self._secret = secret
        self._down: set[str] = set()  # flipped-down (eliminated) cards

    # -- basic state -----------------------------------------------------
    @property
    def remaining(self) -> list[str]:
        """Names still face-up, in board order."""
        return [n for n in self._characters if n not in self._down]

    @property
    def is_solved(self) -> bool:
        return len(self.remaining) == 1

    def flip(self, name: str) -> None:
        if name not in self._characters:
            raise KeyError(name)
        self._down.add(name)

    def reset(self) -> None:
        self._down.clear()

    def check_guess(self, name: str) -> bool:
        if self._secret is None:
            raise RuntimeError("no secret set on this board")
        return name == self._secret

    # -- deduction -------------------------------------------------------
    def ask(self, attr: str, value) -> bool:
        """Ask 'does the secret have attr == value?'.

        Requires a secret. Returns the truthful answer; pair with
        apply_answer() to eliminate candidates.
        """
        if self._secret is None:
            raise RuntimeError("no secret set on this board")
        return self._characters[self._secret].attrs.get(attr) == value

    def apply_answer(self, attr: str, value, answer: bool) -> list[str]:
        """Eliminate every face-up candidate inconsistent with the answer.
        Returns the names eliminated by this answer."""
        eliminated = []
        for name in self.remaining:
            if name == self._secret:
                continue
            has = self._characters[name].attrs.get(attr) == value
            if has != answer:
                self.flip(name)
                eliminated.append(name)
        return eliminated

    def suggest_question(self) -> tuple[str, object] | None:
        """Pick the (attr, value) question that splits the remaining
        candidates most evenly - the greedily most informative question."""
        cands = [self._characters[n] for n in self.remaining]
        if len(cands) < 2:
            return None
        keys = set()
        for c in cands:
            keys.update(c.attrs)
        best, best_score = None, None
        for k in sorted(keys, key=str):
            values = {c.attrs.get(k) for c in cands}
            for v in values:
                yes = sum(1 for c in cands if c.attrs.get(k) == v)
                score = abs(yes - (len(cands) - yes))
                if best_score is None or score < best_score:
                    best, best_score = (k, v), score
        return best


def encode_board(board: Board) -> str:
    """Encode roster + flipped-down state (never the secret) as a
    URL-safe share code."""
    payload = {
        "v": 1,
        "chars": [
            {"name": c.name, "attrs": c.attrs} for c in board._characters.values()
        ],
        "down": sorted(board._down),
    }
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode_board(code: str) -> Board:
    """Rebuild a board from a share code produced by encode_board()."""
    pad = "=" * (-len(code) % 4)
    payload = json.loads(base64.urlsafe_b64decode(code + pad))
    if payload.get("v") != 1:
        raise ValueError("unsupported board code version")
    chars = [Character(c["name"], c.get("attrs", {})) for c in payload["chars"]]
    board = Board(chars)
    for name in payload.get("down", []):
        board.flip(name)
    return board
