# Outside-Box Module Sweep

Leakage-safe module, combination, and sequence sweep.

- Always-first reference: 1691/2656 (63.67%)
- Robust null beaters: 0

## Top Results

- `sequence_2`: 1695/2656 (63.82%), delta +4
- `sequence_4`: 1695/2656 (63.82%), delta +4
- `combo_oral_argument_proxy`: 1691/2656 (63.67%), delta +0
- `combo_oral_argument_proxy__case_theory`: 1691/2656 (63.67%), delta +0
- `combo_oral_argument_proxy__coalition_shape`: 1691/2656 (63.67%), delta +0
- `combo_oral_argument_proxy__lower_reasoning_proxy`: 1691/2656 (63.67%), delta +0
- `sequence_1`: 1691/2656 (63.67%), delta +0
- `combo_lower_reasoning_proxy`: 1684/2656 (63.40%), delta -7
- `combo_case_theory__lower_reasoning_proxy`: 1679/2656 (63.22%), delta -12
- `combo_coalition_shape__lower_reasoning_proxy`: 1671/2656 (62.91%), delta -20
- `sequence_3`: 1659/2656 (62.46%), delta -32
- `combo_coalition_shape`: 1657/2656 (62.39%), delta -34

## Guard

- candidate must beat always_first_party by at least one vote on every rolling fold.
