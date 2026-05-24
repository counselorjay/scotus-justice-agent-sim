from scripts.run_cross_split_oral_policy_transfer import choose_policy, evaluate_transfer


def summary(correct, total=100, delta=0):
    return {
        "aggregate": {
            "baseline": {"correct": 50, "total": total, "accuracy": 0.5},
            "policy": {"correct": correct, "total": total, "accuracy": correct / total, "delta_vs_baseline": delta},
        }
    }


def test_choose_policy_prefers_highest_delta():
    split = {
        "a": {"aggregate": {"a": {"delta_vs_baseline": 1}}},
        "b": {"aggregate": {"b": {"delta_vs_baseline": 3}}},
    }

    assert choose_policy(split, ["a", "b"]) == "b"


def test_evaluate_transfer_reports_regret():
    train = {
        "a": {"aggregate": {"a": {"correct": 60, "total": 100, "accuracy": 0.6, "delta_vs_baseline": 10}}},
        "b": {"aggregate": {"b": {"correct": 55, "total": 100, "accuracy": 0.55, "delta_vs_baseline": 5}}},
    }
    test = {
        "a": {
            "aggregate": {
                "baseline": {"correct": 50, "total": 100, "accuracy": 0.5},
                "a": {"correct": 57, "total": 100, "accuracy": 0.57, "delta_vs_baseline": 7},
            }
        },
        "b": {
            "aggregate": {
                "baseline": {"correct": 50, "total": 100, "accuracy": 0.5},
                "b": {"correct": 62, "total": 100, "accuracy": 0.62, "delta_vs_baseline": 12},
            }
        },
    }

    result = evaluate_transfer(train, test, ["a", "b"])

    assert result["selected_policy"] == "a"
    assert result["test_oracle_policy"] == "b"
    assert result["regret_vs_test_oracle"] == 5
