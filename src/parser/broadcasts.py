"""Independent Lichess Broadcasts import. Retain provenance, not annotations."""
import io
import re
import chess
import chess.pgn

from src.parser.pgn_cleaner import CleanedGame

TAGS = ("Event Site Date Round White Black Result WhiteElo BlackElo WhiteFideId "
        "BlackFideId WhiteTitle BlackTitle ECO TimeControl BroadcastName BroadcastURL GameURL").split()


class Mainline(chess.pgn.GameBuilder):
    def begin_variation(self):
        return chess.pgn.SKIP

    def handle_error(self, error):
        self.game.errors.append(error)


def blocks(stream):
    lines = []
    for line in stream:
        if line.startswith('[Event "') and lines:
            if any(s.strip() for s in lines):
                yield ''.join(lines)
            lines = []
        lines.append(line)
    if any(s.strip() for s in lines):
        yield ''.join(lines)


def rating(value):
    if value and re.fullmatch(r'[0-9]{1,4}', value):
        return int(value) or None


def parse(block, stats, seen):
    headers = chess.pgn.read_headers(io.StringIO(block))
    if not headers or headers.get('Variant', 'Standard') != 'Standard':
        stats['variant'] += 1
        return
    if headers.get('FEN', chess.STARTING_FEN) != chess.STARTING_FEN:
        stats['position'] += 1
        return
    if headers.get('Result') not in ('1-0', '0-1', '1/2-1/2') or any(
            headers.get(side, '?').strip() in ('', '?') for side in ('White', 'Black')):
        stats['incomplete'] += 1
        return
    try:
        game = chess.pgn.read_game(io.StringIO(block), Visitor=Mainline)
        if not game or game.errors or not game.variations or any(not m for m in game.mainline_moves()):
            stats['invalid'] += 1
            return
    except (ValueError, IndexError):
        stats['invalid'] += 1
        return
    h = game.headers
    key = h.get('GameURL') or tuple(h[k] for k in TAGS[:7]) + tuple(game.mainline_moves())
    if key in seen:
        stats['duplicate'] += 1
        return
    seen.add(key)
    for k in list(h):
        if k not in TAGS:
            del h[k]
    h['Source'] = 'Lichess Broadcasts'
    h['License'] = 'https://creativecommons.org/licenses/by-sa/4.0/'
    pgn = game.accept(chess.pgn.StringExporter(columns=None, variations=False, comments=False))
    stats['included'] += 1
    return CleanedGame(h['Event'], h['Site'], h['Date'], h['Round'], h['White'], h['Black'],
                       h['Result'], rating(h.get('WhiteElo')), rating(h.get('BlackElo')),
                       h.get('ECO', ''), pgn.split("\n\n", 1)[-1], pgn + "\n", str(key))


def read_games(stream, stats):
    seen = set()
    for block in blocks(stream):
        stats['raw'] += 1
        row = parse(block, stats, seen)
        if row:
            yield row
