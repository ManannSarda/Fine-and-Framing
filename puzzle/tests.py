import json
import random

from otree.api import Bot, Submission

from . import *


class PlayerBot(Bot):
    def play_round(self):
        p = self.player
        yield Ready
        live_method(p, dict(type='start'))
        # wrong answer first: must not count as solved
        puzzles = json.loads(p.puzzles)
        reply = live_method(p, dict(type='answer', answer='999'))
        assert reply[p.id_in_group]['type'] == 'wrong'
        assert p.n_solved == 0
        target = random.randint(0, len(puzzles))   # solve 0..10 puzzles
        for word in puzzles[:target]:
            live_method(p, dict(type='answer', answer=translate(p, word)))
        assert p.n_solved == target, (p.n_solved, target)
        yield Submission(Puzzle, check_html=False, timeout_happened=True)
        yield RoundResults
