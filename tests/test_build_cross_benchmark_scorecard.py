from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load_script_module():
    path = Path(__file__).resolve().parents[1] / "scripts" / "build_cross_benchmark_scorecard.py"
    spec = importlib.util.spec_from_file_location("build_cross_benchmark_scorecard", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_classify_promotes_only_aggregate_and_fold_safe_candidate():
    module = load_script_module()
    v3 = module.SplitResult(delta_vs_null=3, guard_passed=True)
    v4 = module.SplitResult(delta_vs_null=1, guard_passed=True)

    assert module.classify(v3, v4, mode="pre_decision") == module.PROMOTED


def test_classify_oral_lift_as_optional_overlay_when_fold_unstable():
    module = load_script_module()
    v3 = module.SplitResult(delta_vs_null=20, guard_passed=False)
    v4 = module.SplitResult(delta_vs_null=30, guard_passed=False)

    assert module.classify(v3, v4, mode="post_argument_overlay") == module.OPTIONAL_OVERLAY


def test_transfer_status_flags_failed_v4_transfer():
    module = load_script_module()
    v3 = module.SplitResult(delta_vs_null=24)
    v4 = module.SplitResult(delta_vs_null=-5)

    assert module.transfer_status(v3, v4) == "failed_v4_transfer"


def test_packet_status_flags_v8_positive_but_unstable_packets():
    module = load_script_module()
    v6 = module.SplitResult(delta_vs_null=-11)
    v7 = module.SplitResult(delta_vs_null=-25)
    v8 = module.SplitResult(delta_vs_null=16)

    assert module.packet_status(v6, v7, v8) == "v8_positive_but_packet_transfer_unstable"
