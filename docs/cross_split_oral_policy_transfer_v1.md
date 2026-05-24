# Cross-Split Oral Policy Transfer V1

## Split Scores

### V3

- `availability_margin`: 1952/3005 (64.96%), delta +21
- `questions_only`: 1941/3005 (64.59%), delta +10

### V4

- `availability_margin`: 1689/2656 (63.59%), delta +25
- `questions_only`: 1694/2656 (63.78%), delta +30

## Transfer

- `train_v3_eval_v4`: selected `availability_margin` scored 1689/2656 (63.59%); test oracle `questions_only` scored 1694/2656 (63.78%); regret 5
- `train_v4_eval_v3`: selected `questions_only` scored 1941/3005 (64.59%); test oracle `availability_margin` scored 1952/3005 (64.96%); regret 11
