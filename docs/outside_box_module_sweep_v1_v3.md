# Outside-Box Module Sweep

Leakage-safe module, combination, and sequence sweep.

- Always-first reference: 1936/3005 (64.43%)
- Robust null beaters: 1

## Top Results

- `combo_case_theory__lower_reasoning_proxy`: 1975/3005 (65.72%), delta +39
- `combo_coalition_shape__lower_reasoning_proxy`: 1975/3005 (65.72%), delta +39
- `combo_lower_reasoning_proxy`: 1969/3005 (65.52%), delta +33
- `combo_coalition_shape`: 1957/3005 (65.12%), delta +21
- `combo_oral_argument_proxy__case_theory`: 1955/3005 (65.06%), delta +19
- `combo_oral_argument_proxy__coalition_shape`: 1955/3005 (65.06%), delta +19
- `combo_case_theory__coalition_shape`: 1952/3005 (64.96%), delta +16
- `sequence_2`: 1948/3005 (64.83%), delta +12
- `sequence_4`: 1947/3005 (64.79%), delta +11
- `combo_case_theory`: 1944/3005 (64.69%), delta +8
- `combo_oral_argument_proxy`: 1936/3005 (64.43%), delta +0
- `combo_oral_argument_proxy__lower_reasoning_proxy`: 1935/3005 (64.39%), delta -1

## Guard

- candidate must beat always_first_party by at least one vote on every rolling fold.
