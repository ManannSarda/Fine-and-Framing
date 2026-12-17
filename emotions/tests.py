from otree.api import Bot

from . import *


class PlayerBot(Bot):
    def play_round(self):
        yield Emotions, dict(anger=2, frustration=3, satisfaction=5, happiness=4)
