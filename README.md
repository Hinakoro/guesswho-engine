# guesswho-engine

A tiny, dependency-free Python engine for **Guess Who-style deduction board games**.

You supply a roster of characters, each with a set of attributes. The engine:

- tracks which candidates are still face-up,
- answers yes/no attribute questions about the secret character,
- eliminates every candidate inconsistent with an answer,
- suggests the question that splits the remaining candidates most evenly,
- encodes a board into a short share code — **without ever including the secret**, so a shared board cannot leak the answer.

## Install

```bash
pip install guesswho-engine   # once published to PyPI
# or from source:
pip install .
```

## Quick start

```python
from guesswho_engine import Board, Character

roster = [
    Character("Aki",  {"hat": True,  "hair": "black"}),
    Character("Ben",  {"hat": False, "hair": "black"}),
    Character("Coco", {"hat": True,  "hair": "red"}),
    Character("Dan",  {"hat": False, "hair": "red"}),
]

board = Board(roster, secret="Aki")
answer = board.ask("hat", True)                 # True
board.apply_answer("hat", True, answer)          # eliminates Ben, Dan
print(board.remaining)                           # ['Aki', 'Coco']
print(board.suggest_question())                  # ('hair', 'black')
```

## Share a board

```python
from guesswho_engine import encode_board, decode_board

code = encode_board(board)   # URL-safe string, secret not included
board2 = decode_board(code)  # same roster and flipped-down state
```

## Development

```bash
PYTHONPATH=src python -m pytest tests
```

## License

MIT
