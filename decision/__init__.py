import random

from otree.api import *

import loss_config as cfg

doc = 'Final decision: try to take 0-10 ECUs from the charity allocation.'


class C(BaseConstants):
    NAME_IN_URL = 'decision'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    frame = models.StringField()
    fine_condition = models.StringField()
    fine_multiplier = models.IntegerField()

    dq_charity = models.IntegerField(
        label='If you choose to transfer 0 ECUs, how much will the charity receive?',
        choices=[[0, '0 ECUs'], [5, '5 ECUs'], [10, '10 ECUs']],
        widget=widgets.RadioSelect,
    )
    dq_prob = models.IntegerField(
        label='What is the probability that the transfer will be successful?',
        choices=[[50, '50%'], [85, '85%'], [100, '100%']],
        widget=widgets.RadioSelect,
    )
    dq_balance = models.IntegerField(
        label='If your task balance is 60 ECUs and your attempted transfer of 4 ECUs is '
              'unsuccessful, what will your updated task balance be?',
        choices=[[48, '48 ECUs'], [56, '56 ECUs'], [64, '64 ECUs']],
        widget=widgets.RadioSelect,
    )

    amount = models.IntegerField(
        label='How many ECUs do you want to try to transfer to your own balance?',
        min=0, max=cfg.CHARITY_POOL,
    )
    took_any = models.BooleanField()       # primary outcome: amount > 0
    draw = models.IntegerField()           # random number 1-100 (null if amount == 0)
    success = models.BooleanField()
    fine_paid = models.IntegerField()
    balance_before = models.IntegerField()
    final_balance = models.IntegerField()
    charity_receives = models.IntegerField()


def creating_session(subsession: Subsession):
    for p in subsession.get_players():
        p.frame = p.participant.frame
        p.fine_condition = p.participant.fine
        p.fine_multiplier = cfg.FINE_MULTIPLIER[p.participant.fine]


def correct_balance(player: Player):
    return 60 - 4 * player.fine_multiplier     # 56 (low fine) or 48 (high fine)


class Rules(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            charity=cfg.CHARITY,
            pool=cfg.CHARITY_POOL,
            p_success=cfg.P_SUCCESS,
            p_fail=100 - cfg.P_SUCCESS,
            fail_from=cfg.P_SUCCESS + 1,
            high=player.fine_multiplier == 3,
            mult=player.fine_multiplier,
            example_fail_balance=50 - 5 * player.fine_multiplier,
        )


class Check(Page):
    form_model = 'player'
    form_fields = ['dq_charity', 'dq_prob', 'dq_balance']

    @staticmethod
    def error_message(player: Player, values):
        wrong = []
        if values['dq_charity'] != cfg.CHARITY_POOL:
            wrong.append('If you transfer 0 ECUs, the whole 10 ECUs go to the charity.')
        if values['dq_prob'] != cfg.P_SUCCESS:
            wrong.append('A transfer succeeds with a probability of 85%.')
        if values['dq_balance'] != correct_balance(player):
            if player.fine_multiplier == 1:
                wrong.append('The fine equals the amount you tried to take: 60 - 4 = 56 ECUs.')
            else:
                wrong.append('The fine is three times the amount you tried to take: '
                             '60 - 3 x 4 = 48 ECUs.')
        if wrong:
            return 'Please correct your answers. ' + ' '.join(wrong)

    @staticmethod
    def vars_for_template(player: Player):
        return dict(balance=player.participant.balance)


class Decision(Page):
    form_model = 'player'
    form_fields = ['amount']

    @staticmethod
    def vars_for_template(player: Player):
        return dict(pool=cfg.CHARITY_POOL, charity=cfg.CHARITY)

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        p = player.participant
        amount = player.amount
        balance = p.balance
        player.balance_before = balance
        player.took_any = amount > 0
        if amount == 0:
            player.success = False
            player.fine_paid = 0
            player.charity_receives = cfg.CHARITY_POOL
        else:
            player.draw = random.randint(1, 100)
            player.success = player.draw <= cfg.P_SUCCESS
            if player.success:
                balance += amount
                player.fine_paid = 0
                player.charity_receives = cfg.CHARITY_POOL - amount
            else:
                player.fine_paid = player.fine_multiplier * amount
                balance -= player.fine_paid
                player.charity_receives = cfg.CHARITY_POOL
        player.final_balance = balance
        p.balance = balance
        extra = balance - cfg.PARTICIPATION_ECU
        if cfg.FLOOR_AT_PARTICIPATION_FEE:
            extra = max(extra, 0)
        player.payoff = extra


class Results(Page):
    @staticmethod
    def vars_for_template(player: Player):
        return dict(
            charity=cfg.CHARITY,
            attempted=player.amount > 0,
            amount=player.amount,
            pool=cfg.CHARITY_POOL,
        )


def custom_export(players):
    """One tidy row per participant: Data export > Custom export for this app."""
    yield [
        'participant_code', 'frame', 'fine', 'amount', 'took_any', 'draw', 'success',
        'fine_paid', 'final_balance', 'charity_receives',
        'practice_solved', 'total_solved',
        'anger', 'frustration', 'satisfaction', 'happiness',
    ]
    for pl in players:
        p = pl.participant
        yield [
            p.code, pl.frame, pl.fine_condition, pl.amount, pl.took_any,
            pl.field_maybe_none('draw'), pl.success, pl.fine_paid, pl.final_balance,
            pl.charity_receives,
            p.vars.get('practice_solved'), p.vars.get('total_solved'),
            p.vars.get('anger'), p.vars.get('frustration'),
            p.vars.get('satisfaction'), p.vars.get('happiness'),
        ]


page_sequence = [Rules, Check, Decision, Results]
