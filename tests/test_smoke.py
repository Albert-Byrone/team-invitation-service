def test_team_owner_can_invite_external_email(client):
    """Smoke test: Team owner can invite an external (unregistered) email"""
    # Register a team owner
    owner_response = client.post("/users/register", json={
        "email": "owner@example.com",
        "name": "Team Owner",
        "password": "password123"
    })
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    # Create a team
    team_response = client.post("/teams", json={
        "name": "Test Team",
        "owner_email": owner_email
    })
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    # Invite an external (unregistered) email
    invite_response = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "external@example.com",
        "inviter_email": owner_email
    })
    assert invite_response.status_code == 200
    data = invite_response.json()
    assert data["team_id"] == team_id
    assert data["invitee_email"] == "external@example.com"
    assert data["status"] == "pending"


def test_team_owner_can_invite_registered_user(client):
    """Smoke test: Team owner can invite a registered user"""
    # Register a team owner
    owner_response = client.post("/users/register", json={
        "email": "owner2@example.com",
        "name": "Team Owner 2",
        "password": "password123"
    })
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    # Create a team
    team_response = client.post("/teams", json={
        "name": "Test Team 2",
        "owner_email": owner_email
    })
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    # Register a user to invite
    user_response = client.post("/users/register", json={
        "email": "registered@example.com",
        "name": "Registered User",
        "password": "password123"
    })
    assert user_response.status_code == 200

    # Invite the registered user
    invite_response = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "registered@example.com",
        "inviter_email": owner_email
    })
    assert invite_response.status_code == 200
    data = invite_response.json()
    assert data["team_id"] == team_id
    assert data["invitee_email"] == "registered@example.com"
    assert data["status"] == "pending"


def test_non_owner_cannot_invite_to_team(client):
    """Smoke test: Non-owner cannot invite to a team"""
    # Register a team owner
    owner_response = client.post("/users/register", json={
        "email": "owner3@example.com",
        "name": "Team Owner 3",
        "password": "password123"
    })
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    # Create a team
    team_response = client.post("/teams", json={
        "name": "Test Team 3",
        "owner_email": owner_email
    })
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    # Register a different user (not the owner)
    other_response = client.post("/users/register", json={
        "email": "other@example.com",
        "name": "Other User",
        "password": "password123"
    })
    assert other_response.status_code == 200
    other_email = other_response.json()["email"]

    # Try to invite as non-owner
    invite_response = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "target@example.com",
        "inviter_email": other_email
    })
    assert invite_response.status_code == 403


def test_invitation_redeem_flow(client):
    """Smoke test: Demonstrate invitation redemption flow"""
    # Register a team owner
    owner_response = client.post("/users/register", json={
        "email": "owner4@example.com",
        "name": "Team Owner 4",
        "password": "password123"
    })
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    # Create a team
    team_response = client.post("/teams", json={
        "name": "Test Team 4",
        "owner_email": owner_email
    })
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    # Register a user to invite
    user_response = client.post("/users/register", json={
        "email": "invitee@example.com",
        "name": "Invitee User",
        "password": "password123"
    })
    assert user_response.status_code == 200

    # Create invitation
    invite_response = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "invitee@example.com",
        "inviter_email": owner_email
    })
    assert invite_response.status_code == 200
    invitation_id = invite_response.json()["id"]

    # Redeem the invitation
    redeem_response = client.post("/invitations/redeem", json={
        "invitation_id": invitation_id,
        "email": "invitee@example.com"
    })
    assert redeem_response.status_code == 200
    assert redeem_response.json()["status"] == "redeemed"


def test_duplicate_invitation_behavior(client):
    """Smoke test: Demonstrate duplicate invitation behavior"""
    # Register a team owner
    owner_response = client.post("/users/register", json={
        "email": "owner5@example.com",
        "name": "Team Owner 5",
        "password": "password123"
    })
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    # Create a team
    team_response = client.post("/teams", json={
        "name": "Test Team 5",
        "owner_email": owner_email
    })
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    # Create first invitation
    first_invite = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "duplicate@example.com",
        "inviter_email": owner_email
    })
    assert first_invite.status_code == 200
    first_data = first_invite.json()

    # Create duplicate invitation for same email
    duplicate_invite = client.post("/invitations", json={
        "team_id": team_id,
        "invitee_email": "duplicate@example.com",
        "inviter_email": owner_email
    })
    assert duplicate_invite.status_code == 200
    duplicate_data = duplicate_invite.json()

    # Verify both invitations return success
    assert duplicate_data["status"] == "pending"
