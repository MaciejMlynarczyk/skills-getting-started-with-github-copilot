"""
Backend tests for the Mergington High School FastAPI application.

Each test follows the AAA pattern:
    Arrange  – prepare any required data / state
    Act      – execute a single HTTP request
    Assert   – verify the response status and/or resulting state
"""


# ---------------------------------------------------------------------------
# GET / and GET /activities
# ---------------------------------------------------------------------------


def test_root_redirects(client):
    # Arrange – no extra setup needed
    # Act
    response = client.get("/", follow_redirects=True)
    # Assert
    assert response.status_code == 200


def test_get_activities_returns_200(client):
    # Arrange – no extra setup needed
    # Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200


def test_get_activities_shape(client):
    # Arrange – known activity that must be present in initial state
    expected_activity = "Chess Club"
    # Act
    response = client.get("/activities")
    # Assert
    body = response.json()
    assert isinstance(body, dict)
    assert expected_activity in body
    assert "participants" in body[expected_activity]


# ---------------------------------------------------------------------------
# POST /activities/{activity_name}/signup
# ---------------------------------------------------------------------------


def test_signup_success(client):
    # Arrange
    activity_name = "Soccer Team"
    email = "newstudent@mergington.edu"
    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 200
    assert email in response.json()["message"]


def test_signup_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Nonexistent Activity"
    email = "someone@mergington.edu"
    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 404


def test_signup_duplicate_email_returns_400(client):
    # Arrange – sign up once so the second attempt is a duplicate
    activity_name = "Soccer Team"
    email = "duplicate@mergington.edu"
    client.post(f"/activities/{activity_name}/signup", params={"email": email})
    # Act – attempt to sign up the same email again
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 400


# ---------------------------------------------------------------------------
# DELETE /activities/{activity_name}/signup
# ---------------------------------------------------------------------------


def test_unregister_success(client):
    # Arrange – Chess Club already has michael@mergington.edu in initial state
    activity_name = "Chess Club"
    email = "michael@mergington.edu"
    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert – removal confirmed by the endpoint response
    assert response.status_code == 200
    # Assert – subsequent read confirms the participant is gone
    activities_response = client.get("/activities")
    participants = activities_response.json()[activity_name]["participants"]
    assert email not in participants


def test_unregister_unknown_activity_returns_404(client):
    # Arrange
    activity_name = "Nonexistent Activity"
    email = "someone@mergington.edu"
    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 404


def test_unregister_not_signed_up_returns_404(client):
    # Arrange – this email is not in Soccer Team's participants
    activity_name = "Soccer Team"
    email = "notregistered@mergington.edu"
    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    # Assert
    assert response.status_code == 404
