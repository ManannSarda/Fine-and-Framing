from os import environ

SESSION_CONFIGS = [
    dict(
        name='fine_and_framing',
        display_name='Fine and framing: charity taking (2x2)',
        app_sequence=['instructions', 'puzzle', 'emotions', 'decision'],
        num_demo_participants=4,
        # 'balanced' = random order within blocks of 4 so all four cells fill evenly.
        # Or force one cell for testing: 'gain_low', 'gain_high', 'loss_low', 'loss_high'.
        treatment='balanced',
    ),
]

# 10 ECUs = $1.00, plus the $3.00 participation fee
SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=0.10, participation_fee=3.00, doc=""
)

PARTICIPANT_FIELDS = [
    'frame', 'fine', 'balance',
    'practice_solved', 'total_solved',
    'anger', 'frustration', 'satisfaction', 'happiness',
]
SESSION_FIELDS = []

LANGUAGE_CODE = 'en'
REAL_WORLD_CURRENCY_CODE = 'USD'
USE_POINTS = True
POINTS_CUSTOM_NAME = 'ECUs'

ADMIN_USERNAME = 'admin'
# set the password in an environment variable before running a real session
ADMIN_PASSWORD = environ.get('OTREE_ADMIN_PASSWORD')

DEMO_PAGE_INTRO_HTML = """ """

SECRET_KEY = 'change-me-before-a-real-session'
