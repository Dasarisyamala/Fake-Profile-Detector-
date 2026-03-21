# Datasets

This folder contains additional datasets used by `train_model.py`.

## Files

- `base_profiles.csv`: A larger baseline dataset with manually curated fake/genuine patterns.
- `augmented_profiles.csv`: Extra synthetic rows for better generalization.
- `instagram_collected.csv`: Rows collected from real public Instagram usernames using `instagram_loader.py`.

## Schema

All dataset files must include these columns:

- `followers` (int)
- `following` (int)
- `posts` (int)
- `label` (int: `0` = genuine, `1` = fake/bot)

## Collecting Real Profiles

Use `instagram_loader.py` to collect profile stats and append to `instagram_collected.csv`.
