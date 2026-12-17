import itertools
import json
import random
import time

from otree.api import *

import loss_config as cfg

doc = 'Timed letter-to-number puzzles. Round 1 is an unpaid practice round.'


class C(BaseConstants):
    NAME_IN_URL = 'puzzle'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1 + cfg.PAID_ROUNDS   # round 1 = practice


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    key = models.LongStringField()        # JSON {"A": 3, ...}
    puzzles = models.LongStringField()    # JSON ["CAB", ...]
    n_solved = models.IntegerField(initial=0)
    n_attempts = models.IntegerField(initial=0)
    started_at = models.FloatField()      # server time of the first live message
    balance_start = models.IntegerField()
    balance_end = models.IntegerField()
    delta = models.IntegerField()         # change in balance this round


def is_practice(player: Player):
    return player.round_number == 1


def seconds_for(player: Player):
    return cfg.PRACTICE_SECONDS if is_practice(player) else cfg.ROUND_SECONDS


def creating_session(subsession: Subsession):
    letters = list(cfg.KEY_LETTERS)
    for p in subsession.get_players():
        if subsession.round_number == 1:
            digits = list(range(1, len(letters) + 1))      # practice uses A=1 ... E=5
        else:
            digits = random.sample(range(1, len(letters) + 1), len(letters))
        p.key = json.dumps(dict(zip(letters, digits)))
        words = [''.join(w) for w in itertools.permutations(letters, 3)]
        p.puzzles = json.dumps(random.sample(words, cfg.PUZZLES_PER_ROUND))


def translate(player: Player, word: str):
    key = json.loads(player.key)
    return ''.join(str(key[ch]) for ch in word)


def state_message(player: Player):
    puzzles = json.loads(player.puzzles)
    finished = player.n_solved >= len(puzzles)
    return dict(
        type='state',
        index=player.n_solved + 1,
        total=len(puzzles),
        word=None if finished else puzzles[player.n_solved],
        solved=player.n_solved,
        finished=finished,
    )


def live_method(player: Player, data):
    kind = data.get('type')
    if kind == 'start':
        if player.field_maybe_none('started_at') is None:
            player.started_at = time.time()
        return {player.id_in_group: state_message(player)}

    if kind == 'answer':
        started = player.field_maybe_none('started_at')
        # 3 s of grace for network delay; the page itself also ends at the timer
        if started is not None and time.time() > started + seconds_for(player) + 3:
            return {player.id_in_group: dict(type='timeup')}
        puzzles = json.loads(player.puzzles)
        if player.n_solved >= len(puzzles):
            return {player.id_in_group: state_message(player)}
        player.n_attempts += 1
        answer = str(data.get('answer', '')).strip()
        if answer == translate(player, puzzles[player.n_solved]):
            player.n_solved += 1
            msg = state_message(player)
            msg['correct'] = True
            return {player.id_in_group: msg}
        return {player.id_in_group: dict(type='wrong')}


class Ready(Page):
    @staticmethod
    def vars_for_template(player: Player):
        practice = is_practice(player)
        return dict(
            practice=practice,
            first_paid=player.round_number == 2,
            paid_round=player.round_number - 1,
            paid_rounds=cfg.PAID_ROUNDS,
            seconds=seconds_for(player),
            balance=player.participant.balance,
        )


class Puzzle(Page):
    live_method = live_method
    timer_text = 'Time left in this round:'

    @staticmethod
    def get_timeout_seconds(player: Player):
        return seconds_for(player)

    @staticmethod
    def vars_for_template(player: Player):
        key = json.loads(player.key)
        return dict(
            practice=is_practice(player),
            paid_round=player.round_number - 1,
            paid_rounds=cfg.PAID_ROUNDS,
            balance=player.participant.balance,
            key_items=[dict(letter=k, digit=v) for k, v in key.items()],
            total=cfg.PUZZLES_PER_ROUND,
        )

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        p = player.participant
        if is_practice(player):
            p.practice_solved = player.n_solved
            return
        if player.field_maybe_none('balance_end') is not None:
            return    # already settled (guards against a repeated submission)
        solved = player.n_solved
        if p.frame == 'gain':
            delta = solved
        else:
            delta = -(cfg.PUZZLES_PER_ROUND - solved)
        player.balance_start = p.balance
        player.delta = delta
        player.balance_end = p.balance + delta
        p.balance = player.balance_end
        p.total_solved = p.total_solved + solved


class RoundResults(Page):
    @staticmethod
    def vars_for_template(player: Player):
        practice = is_practice(player)
        solved = player.n_solved
        d = dict(
            practice=practice,
            solved=solved,
            unsolved=cfg.PUZZLES_PER_ROUND - solved,
            total=cfg.PUZZLES_PER_ROUND,
            paid_round=player.round_number - 1,
            paid_rounds=cfg.PAID_ROUNDS,
            last_round=player.round_number == C.NUM_ROUNDS,
        )
        if not practice:
            d.update(
                gain=player.participant.frame == 'gain',
                balance_start=player.balance_start,
                balance_end=player.balance_end,
                abs_delta=abs(player.delta),
            )
        return d


page_sequence = [Ready, Puzzle, RoundResults]
