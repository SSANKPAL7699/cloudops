from app.services.incident_policy import evaluate_health


def test_healthy_service():
    result = evaluate_health(True, 0, False)

    assert result.status == "healthy"
    assert result.consecutive_failures == 0
    assert not result.open_incident


def test_first_failure():
    result = evaluate_health(False, 0, False)

    assert result.status == "degraded"
    assert result.consecutive_failures == 1
    assert not result.open_incident


def test_second_failure():
    result = evaluate_health(False, 1, False)

    assert result.status == "degraded"
    assert result.consecutive_failures == 2
    assert not result.open_incident


def test_third_failure_opens_incident():
    result = evaluate_health(False, 2, False)

    assert result.status == "down"
    assert result.consecutive_failures == 3
    assert result.open_incident


def test_duplicate_incident_prevention():
    result = evaluate_health(False, 3, True)

    assert result.status == "down"
    assert not result.open_incident


def test_service_recovery():
    result = evaluate_health(True, 5, True)

    assert result.status == "healthy"
    assert result.consecutive_failures == 0
    assert result.resolve_incident


def test_transient_failure_recovery():
    result = evaluate_health(True, 1, False)

    assert result.status == "healthy"
    assert result.consecutive_failures == 0
    assert not result.resolve_incident
