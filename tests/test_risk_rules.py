from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


CLEAN_TX = {
    "device_risk_score": 10,
    "is_international": 0,
    "amount_usd": 50,
    "velocity_24h": 1,
    "failed_logins_24h": 0,
    "prior_chargebacks": 0,
}


def _score(**overrides):
    return score_transaction({**CLEAN_TX, **overrides})


def test_clean_transaction_scores_zero():
    assert _score() == 0


def test_high_risk_device_adds_risk():
    assert _score(device_risk_score=85) == 25
    assert _score(device_risk_score=50) == 10


def test_international_adds_risk():
    assert _score(is_international=1) == 15


def test_high_velocity_adds_risk():
    assert _score(velocity_24h=8) == 20
    assert _score(velocity_24h=4) == 5


def test_prior_chargebacks_add_risk():
    assert _score(prior_chargebacks=1) == 5
    assert _score(prior_chargebacks=3) == 20


def test_worst_case_profile_is_high_risk():
    tx = {
        "device_risk_score": 85,
        "is_international": 1,
        "amount_usd": 1250,
        "velocity_24h": 6,
        "failed_logins_24h": 5,
        "prior_chargebacks": 0,
    }
    assert label_risk(score_transaction(tx)) == "high"


def test_failed_logins_add_risk():
    assert _score(failed_logins_24h=5) == 20
    assert _score(failed_logins_24h=2) == 10
    assert _score(failed_logins_24h=1) == 0


def test_amount_tiers_add_risk():
    assert _score(amount_usd=1000) == 25
    assert _score(amount_usd=500) == 10
    assert _score(amount_usd=499.99) == 0
