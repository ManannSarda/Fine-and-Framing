import random

from otree.api import *

import loss_config as cfg

doc = 'Welcome, instructions, treatment assignment and comprehension check 1.'

CONDITIONS = [(f, x) for f in ('gain', 'loss') for x in ('low', 'high')]


class C(BaseConstants):
    NAME_IN_URL = 'instructions'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    frame = models.StringField()   # 'gain' or 'loss'
    fine = models.StringField()    # 'low' (1x) or 'high' (3x)

    q_rounds = models.IntegerField(
        label='How many paid rounds will you play?',
        widget=widgets.RadioSelect,
    )
    q_time = models.IntegerField(
        label='How much time do you have to complete each round?',
        widget=widgets.RadioSelect,
    )
    q_effect = models.StringField(
        label='Suppose you solve 7 puzzles successfully in one round. '
              'How will this change the balance shown to you?',
        widget=widgets.RadioSelect,
    )


def creating_session(subsession: Subsession):
    config = subsession.session.config.get('treatment', 'balanced')
    players = subsession.get_players()
    if config == 'balanced':
        plan = []
        while len(plan) < len(players):
            block = CONDITIONS.copy()
            random.shuffle(block)
            plan.extend(block)
    else:
        frame, fine = config.split('_')
        plan = [(frame, fine)] * len(players)
    for p, (frame, fine) in zip(players, plan):
        p.frame, p.fine = frame, fine
        p.participant.frame = frame
        p.participant.fine = fine
        p.participant.balance = cfg.START_BALANCE[frame]
        p.participant.practice_solved = 0
        p.participant.total_solved = 0


# Answer options are built from loss_config, so they stay correct if you change the numbers.
def q_rounds_choices(player: Player):
    n = cfg.PAID_ROUNDS
    return [[v, str(v)] for v in (n, 2 * n, n - 1)]


def q_time_choices(player: Player):
    t = cfg.ROUND_SECONDS
    return [[v, f'{v} seconds'] for v in (t, t // 2, t * 3 // 4)]


def q_effect_choices(player: Player):
    if player.frame == 'gain':
        return [['up10', 'Increase by 10 ECUs'], ['up7', 'Increase by 7 ECUs'],
                ['up5', 'Increase by 5 ECUs']]
    return [['down3', 'Decrease by 3 ECUs'], ['down7', 'Decrease by 7 ECUs'],
            ['up3', 'Increase by 3 ECUs']]


def correct_effect(player: Player):
    return 'up7' if player.frame == 'gain' else 'down3'


class Welcome(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(charity=cfg.CHARITY, pool=cfg.CHARITY_POOL)


class TaskInstructions(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            paid_rounds=cfg.PAID_ROUNDS,
            per_round=cfg.PUZZLES_PER_ROUND,
            round_seconds=cfg.ROUND_SECONDS,
            practice_seconds=cfg.PRACTICE_SECONDS,
        )


class PaymentRules(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            gain=player.frame == 'gain',
            start=cfg.START_BALANCE[player.frame],
            per_round=cfg.PUZZLES_PER_ROUND,
        )


class Comprehension(Page):
    form_model = 'player'
    form_fields = ['q_rounds', 'q_time', 'q_effect']

    @staticmethod
    def error_message(player: Player, values):
        wrong = []
        if values['q_rounds'] != cfg.PAID_ROUNDS:
            wrong.append(f'There are {cfg.PAID_ROUNDS} paid rounds (after an unpaid practice round).')
        if values['q_time'] != cfg.ROUND_SECONDS:
            wrong.append(f'Each paid round lasts {cfg.ROUND_SECONDS} seconds.')
        if values['q_effect'] != correct_effect(player):
            if player.frame == 'gain':
                wrong.append('You earn 1 ECU for every puzzle you solve, so 7 solved '
                             'puzzles increase your balance by 7 ECUs.')
            else:
                wrong.append('Each unsolved puzzle (out of 10) costs 1 ECU, so solving 7 '
                             'means 3 unsolved puzzles and a decrease of 3 ECUs.')
        if wrong:
            return 'Please correct your answers. ' + ' '.join(wrong)


page_sequence = [Welcome, TaskInstructions, PaymentRules, Comprehension]
