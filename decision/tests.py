import random

from otree.api import Bot, Submission

from . import *


class PlayerBot(Bot):
    def play_round(self):
        yield Rules
        fine = self.player.fine_multiplier
        yield Check, dict(dq_charity=10, dq_prob=85, dq_balance=60 - 4 * fine)
        amount = random.choice([0, 1, 5, 10])
        before = self.participant.balance
        yield Decision, dict(amount=amount)
        yield Submission(Results, check_html=False)
        pl = self.player
        assert pl.took_any == (amount > 0)
        if amount == 0:
            assert pl.final_balance == before and pl.charity_receives == 10
        elif pl.success:
            assert pl.final_balance == before + amount and pl.charity_receives == 10 - amount
        else:
            assert pl.final_balance == before - fine * amount and pl.charity_receives == 10
        assert pl.final_balance == self.participant.balance
