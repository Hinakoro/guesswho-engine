from guesswho_engine import Board, Character, encode_board, decode_board

ROSTER = [
    Character("Aki", {"hat": True, "hair": "black"}),
    Character("Ben", {"hat": False, "hair": "black"}),
    Character("Coco", {"hat": True, "hair": "red"}),
    Character("Dan", {"hat": False, "hair": "red"}),
]

def test_ask_and_eliminate():
    b = Board(ROSTER, secret="Aki")
    assert b.ask("hat", True) is True
    out = b.apply_answer("hat", True, True)
    assert sorted(out) == ["Ben", "Dan"]
    assert b.remaining == ["Aki", "Coco"]

def test_solved_and_guess():
    b = Board(ROSTER, secret="Coco")
    b.apply_answer("hair", "red", b.ask("hair", "red"))
    b.apply_answer("hat", True, b.ask("hat", True))
    assert b.is_solved and b.remaining == ["Coco"]
    assert b.check_guess("Coco") is True
    assert b.check_guess("Aki") is False

def test_share_code_roundtrip_without_secret():
    b = Board(ROSTER, secret="Aki")
    b.flip("Ben")
    code = encode_board(b)
    b2 = decode_board(code)
    assert b2.remaining == ["Aki", "Coco", "Dan"]
    # secret is never shared
    try:
        b2.check_guess("Aki")
        assert False, "secret leaked into share code"
    except RuntimeError:
        pass

def test_suggest_question_splits():
    b = Board(ROSTER, secret="Aki")
    q = b.suggest_question()
    assert q is not None and q[0] in ("hat", "hair")
