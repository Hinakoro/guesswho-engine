"""guesswho-engine: a tiny engine for Guess Who-style deduction board games.

You supply a roster of characters, each with a set of attributes.
The engine tracks which candidates are still possible, applies
yes/no answers to attribute questions, and can encode/decode a
board state to a short share code (the same idea used by online
character-guessing boards to share a board by URL or text).
"""
from .core import Board, Character, encode_board, decode_board

__all__ = ["Board", "Character", "encode_board", "decode_board"]
__version__ = "0.1.0"
