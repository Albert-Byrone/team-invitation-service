import pytest
from fastapi.testclient import TestClient

from app.main import app, invitations, team_memberships, teams, user_teams, users


@pytest.fixture(autouse=True)
def reset_state():
    users.clear()
    teams.clear()
    team_memberships.clear()
    invitations.clear()
    user_teams.clear()
    yield
    users.clear()
    teams.clear()
    team_memberships.clear()
    invitations.clear()
    user_teams.clear()


@pytest.fixture
def client():
    return TestClient(app)