# Loss framing and charity taking (oTree 6)

2 (Gain vs Loss framing) x 2 (Low 1x vs High 3x fine), between subjects.

## Run it
    pip install otree
## open a terminal inside the project folder (the one containing settings.py)
    otree devserver          # then open http://localhost:8000 and click the session
    otree test fine_and_framing  # runs bots through every page

## Files
- `loss_config.py`  all numbers (balances, rounds, seconds, 85%, fine multiples, charity name)
- `settings.py`     session config; `treatment='balanced'` or e.g. `'loss_high'` to force one cell
- `instructions/`   welcome, task + payment rules (frame-specific), comprehension check
- `puzzle/`         practice round + 5 paid rounds; live answer checking; balance updates
- `emotions/`       anger, frustration, satisfaction, happiness (1-7)
- `decision/`       rules (fine-specific), comprehension check, take 0-10 ECUs, 85% draw, payment

## Data
Admin > Data > "Custom export" for `decision` gives one tidy row per participant
(frame, fine, amount, took_any, success, balances, emotions, puzzles solved).
Puzzle-level data is under the `puzzle` app export.
