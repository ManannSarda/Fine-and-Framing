"""Experiment-wide parameters. Change numbers here, not in the apps."""

# Starting balances (ECUs). Both frames can end at the same maximum:
#   gain: 30 + 5 rounds x 10 puzzles = 80     loss: 80 - 0 unsolved = 80
START_BALANCE = dict(gain=30, loss=80)
PARTICIPATION_ECU = 30            # = $3.00 at 10 ECUs per dollar

PAID_ROUNDS = 5
PUZZLES_PER_ROUND = 10
ROUND_SECONDS = 60
PRACTICE_SECONDS = 30
KEY_LETTERS = 'ABCDE'

CHARITY = 'Food Finders Food Bank'   # one name everywhere (the draft also said Red Cross)
CHARITY_POOL = 10                    # ECUs set aside for the donation
P_SUCCESS = 85                       # percent chance a transfer goes through
FINE_MULTIPLIER = dict(low=1, high=3)

# The instructions say the participation payment is never affected by the decision.
# True  -> extra earnings (final balance - 30 ECUs) are floored at 0, so a fine can
#          never push the total below the $3.00 participation payment.
# False -> fines can eat into the participation payment (total could drop below $3).
FLOOR_AT_PARTICIPATION_FEE = True
