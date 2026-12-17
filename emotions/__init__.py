from otree.api import *

doc = 'Four-item emotion survey (1-7).'

SCALE = [[i, str(i)] for i in range(1, 8)]


def rating(label):
    return models.IntegerField(
        label=label, choices=SCALE, widget=widgets.RadioSelectHorizontal
    )


class C(BaseConstants):
    NAME_IN_URL = 'emotions'
    PLAYERS_PER_GROUP = None
    NUM_ROUNDS = 1


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    pass


class Player(BasePlayer):
    anger = rating('Anger')
    frustration = rating('Frustration')
    satisfaction = rating('Satisfaction')
    happiness = rating('Happiness')


class Emotions(Page):
    form_model = 'player'
    form_fields = ['anger', 'frustration', 'satisfaction', 'happiness']

    @staticmethod
    def before_next_page(player: Player, timeout_happened):
        p = player.participant
        p.anger = player.anger
        p.frustration = player.frustration
        p.satisfaction = player.satisfaction
        p.happiness = player.happiness


page_sequence = [Emotions]
