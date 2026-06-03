import copy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_get_activities_returns_activity_data(client):
    response = client.get("/activities")

    assert response.status_code == 200
    result = response.json()
    assert isinstance(result, dict)
    assert "Chess Club" in result
    assert result["Chess Club"]["schedule"] == "Fridays, 3:30 PM - 5:00 PM"


def test_signup_for_activity_adds_participant(client):
    activity_name = "Basketball Team"
    email = "newstudent@mergington.edu"
    encoded_activity = quote(activity_name, safe="")

    response = client.post(f"/activities/{encoded_activity}/signup?email={email}")

    assert response.status_code == 200
    assert email in activities[activity_name]["participants"]
    assert response.json()["message"] == f"Signed up {email} for {activity_name}"


def test_remove_participant_from_activity(client):
    activity_name = "Chess Club"
    email = "michael@mergington.edu"
    encoded_activity = quote(activity_name, safe="")

    response = client.delete(f"/activities/{encoded_activity}/participants?email={email}")

    assert response.status_code == 200
    assert email not in activities[activity_name]["participants"]
    assert response.json()["message"] == f"Removed {email} from {activity_name}"


def test_remove_missing_participant_returns_404(client):
    activity_name = "Basketball Team"
    email = "missing@mergington.edu"
    encoded_activity = quote(activity_name, safe="")

    response = client.delete(f"/activities/{encoded_activity}/participants?email={email}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
