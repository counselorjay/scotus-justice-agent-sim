# Portfolio Reliability Selector Results

Predeclared reliability gates for broad portfolio overrides.
Each gate learns only from prior rolling folds.

- Always-first reference: 1936/3005 (64.43%)
- Thresholds: {'min_net_gain': 3, 'min_precision': 0.6, 'min_support': 20}

## Results

- `portfolio_global_reliability_gate`: 1931/3005 (64.26%), delta -5, switches 49, guard False
- `portfolio_segment_reliability_gate`: 1932/3005 (64.29%), delta -4, switches 74, guard False
