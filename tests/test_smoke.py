def test_team_owner_can_invite_external_email(client):
    owner_response = client.post(
        "/users/register",
        json={
            "email": "owner@example.com",
            "name": "Team Owner",
            "password": "password123",
        },
    )
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    team_response = client.post(
        "/teams",
        json={
            "name": "Test Team",
            "owner_email": owner_email,
        },
    )
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    invite_response = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "external@example.com",
            "inviter_email": owner_email,
        },
    )

    assert invite_response.status_code == 200
    data = invite_response.json()
    assert data["team_id"] == team_id
    assert data["invitee_email"] == "external@example.com"
    assert data["status"] == "pending"


def test_team_owner_can_invite_registered_user(client):
    owner_response = client.post(
        "/users/register",
        json={
            "email": "owner2@example.com",
            "name": "Team Owner 2",
            "password": "password123",
        },
    )
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    team_response = client.post(
        "/teams",
        json={
            "name": "Test Team 2",
            "owner_email": owner_email,
        },
    )
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    user_response = client.post(
        "/users/register",
        json={
            "email": "registered@example.com",
            "name": "Registered User",
            "password": "password123",
        },
    )
    assert user_response.status_code == 200

    invite_response = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "registered@example.com",
            "inviter_email": owner_email,
        },
    )

    assert invite_response.status_code == 200
    data = invite_response.json()
    assert data["team_id"] == team_id
    assert data["invitee_email"] == "registered@example.com"
    assert data["status"] == "pending"


def test_non_owner_cannot_invite_to_team(client):
    owner_response = client.post(
        "/users/register",
        json={
            "email": "owner3@example.com",
            "name": "Team Owner 3",
            "password": "password123",
        },
    )
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    team_response = client.post(
        "/teams",
        json={
            "name": "Test Team 3",
            "owner_email": owner_email,
        },
    )
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    other_response = client.post(
        "/users/register",
        json={
            "email": "other@example.com",
            "name": "Other User",
            "password": "password123",
        },
    )
    assert other_response.status_code == 200
    other_email = other_response.json()["email"]

    invite_response = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "target@example.com",
            "inviter_email": other_email,
        },
    )

    assert invite_response.status_code == 403


def test_invitation_redeem_flow(client):
    owner_response = client.post(
        "/users/register",
        json={
            "email": "owner4@example.com",
            "name": "Team Owner 4",
            "password": "password123",
        },
    )
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    team_response = client.post(
        "/teams",
        json={
            "name": "Test Team 4",
            "owner_email": owner_email,
        },
    )
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    user_response = client.post(
        "/users/register",
        json={
            "email": "invitee@example.com",
            "name": "Invitee User",
            "password": "password123",
        },
    )
    assert user_response.status_code == 200

    invite_response = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "invitee@example.com",
            "inviter_email": owner_email,
        },
    )
    assert invite_response.status_code == 200
    invitation_id = invite_response.json()["id"]

    redeem_response = client.post(
        "/invitations/redeem",
        json={
            "invitation_id": invitation_id,
            "email": "invitee@example.com",
        },
    )

    assert redeem_response.status_code == 200
    assert redeem_response.json()["status"] == "redeemed"


def test_duplicate_invitation_behavior(client):
    owner_response = client.post(
        "/users/register",
        json={
            "email": "owner5@example.com",
            "name": "Team Owner 5",
            "password": "password123",
        },
    )
    assert owner_response.status_code == 200
    owner_email = owner_response.json()["email"]

    team_response = client.post(
        "/teams",
        json={
            "name": "Test Team 5",
            "owner_email": owner_email,
        },
    )
    assert team_response.status_code == 200
    team_id = team_response.json()["id"]

    first_invite = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "duplicate@example.com",
            "inviter_email": owner_email,
        },
    )
    assert first_invite.status_code == 200

    duplicate_invite = client.post(
        "/invitations",
        json={
            "team_id": team_id,
            "invitee_email": "duplicate@example.com",
            "inviter_email": owner_email,
        },
    )

    assert duplicate_invite.status_code == 200
    assert duplicate_invite.json()["status"] == "pending"