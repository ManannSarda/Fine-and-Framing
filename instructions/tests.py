from otree.api import Bot, SubmissionMustFail

from . import *
import loss_config as cfg


class PlayerBot(Bot):
    def play_round(self):
        yield Welcome
        yield TaskInstructions
        yield PaymentRules
        # first try wrong on purpose: must be rejected with feedback
        yield SubmissionMustFail(Comprehension, dict(q_rounds=2 * cfg.PAID_ROUNDS, q_time=cfg.ROUND_SECONDS // 2, q_effect='up10'))
        right = 'up7' if self.player.frame == 'gain' else 'down3'
        yield Comprehension, dict(q_rounds=cfg.PAID_ROUNDS, q_time=cfg.ROUND_SECONDS, q_effect=right)
