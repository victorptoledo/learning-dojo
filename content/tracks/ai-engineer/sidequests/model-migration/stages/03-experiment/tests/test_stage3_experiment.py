"""Stage 3 contract: an A/B test sized in advance, checked for a broken split, and read honestly."""

import pytest

from migration import Comparison, compare_rates, decide, sample_size, srm_p_value


def test_sample_size_per_arm():
    assert sample_size(0.10, 0.02) == 3841
    assert sample_size(0.5, 0.05) == 1565
    assert sample_size(0.10, 0.01) > 4 * 3841 - 2000
    with pytest.raises(ValueError):
        sample_size(0.10, 0)
    with pytest.raises(ValueError):
        sample_size(0.95, 0.05)


def test_sample_ratio_mismatch():
    assert srm_p_value(5000, 5000) == 1.0
    assert srm_p_value(5100, 4900) == 0.0455
    assert srm_p_value(5300, 4700) < 0.001
    assert srm_p_value(2000, 8000, share_a=0.2) == 1.0


def test_comparing_two_rates():
    assert compare_rates(400, 4000, 480, 4000) == Comparison(0.02, 0.0043, 0.0063, 0.0337)
    assert compare_rates(400, 4000, 420, 4000) == Comparison(0.005, 0.461, -0.0083, 0.0183)


def experiment(primary, **guardrails):
    return {"primary": primary, "guardrails": guardrails}


def test_the_decision():
    assert decide(experiment((400, 4000, 480, 4000)), 3841) == "ship"
    assert decide(experiment((480, 4000, 400, 4000)), 3841) == "stop: primary got worse"
    assert decide(experiment((400, 4000, 420, 4000)), 3841) == "no difference"
    assert decide(experiment((400, 3000, 480, 3000)), 3841) == "keep running"
    assert decide(experiment((400, 4300, 480, 3700)), 3841) == "invalid: sample ratio mismatch"


def test_a_guardrail_can_stop_a_winner():
    worse = experiment((400, 4000, 480, 4000), complaints=(40, 4000, 70, 4000), latency=(10, 4000, 9, 4000))
    assert decide(worse, 3841) == "stop: complaints got worse"
    fine = experiment((400, 4000, 480, 4000), complaints=(40, 4000, 45, 4000))
    assert decide(fine, 3841) == "ship"
