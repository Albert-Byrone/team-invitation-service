from typing import Dict, List

import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

app = FastAPI()

users: Dict[str, Dict] = {}
teams: Dict[str, Dict] = {}
team_memberships: Dict[str, List[str]] = {}
invitations: Dict[str, Dict] = {}
user_teams: Dict[str, List[str]] = {}


class UserCreate(BaseModel):
    email: EmailStr
    name: str
    password: str


class TeamCreate(BaseModel):
    name: str
    owner_email: EmailStr


class InvitationCreate(BaseModel):
    team_id: str
    invitee_email: EmailStr
    inviter_email: EmailStr


class InvitationRedeem(BaseModel):
    invitation_id: str
    email: EmailStr


@app.post("/users/register")
def register_user(user: UserCreate):
    if user.email in users:
        raise HTTPException(status_code=400, detail="User already exists")

    users[user.email] = {
        "email": user.email,
        "name": user.name,
        "id": str(uuid.uuid4()),
    }
    user_teams[user.email] = []

    return users[user.email]


@app.post("/teams")
def create_team(team: TeamCreate):
    if team.owner_email not in users:
        raise HTTPException(status_code=404, detail="Owner not found")

    team_id = str(uuid.uuid4())
    teams[team_id] = {
        "id": team_id,
        "name": team.name,
        "owner_email": team.owner_email,
    }
    team_memberships[team_id] = [team.owner_email]
    user_teams[team.owner_email].append(team_id)

    return teams[team_id]


@app.post("/invitations")
def create_invitation(invitation: InvitationCreate):
    team = teams.get(invitation.team_id)
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")

    if team["owner_email"] != invitation.inviter_email:
        raise HTTPException(status_code=403, detail="Only team owners can invite")

    invitee_is_registered = invitation.invitee_email in users

    existing_invitation = None
    for inv_data in invitations.values():
        if (
            inv_data["team_id"] == invitation.team_id
            and inv_data["invitee_email"] == invitation.invitee_email
            and inv_data["status"] == "pending"
        ):
            existing_invitation = inv_data
            break

    if existing_invitation:
        invitation_id = existing_invitation["id"]
    else:
        invitation_id = str(uuid.uuid4())
        invitations[invitation_id] = {
            "id": invitation_id,
            "team_id": invitation.team_id,
            "invitee_email": invitation.invitee_email,
            "inviter_email": invitation.inviter_email,
            "status": "pending",
        }

    response = {
        "id": invitation_id,
        "team_id": invitation.team_id,
        "invitee_email": invitation.invitee_email,
        "status": "pending",
    }

    # SECURITY: The following response fields may expose sensitive state
    if invitee_is_registered:
        response["user_exists"] = True  # Privacy leak: reveals account exists

    if existing_invitation:
        response["message"] = "Invitation already exists"  # Privacy leak: reveals pending invitation

    return response


@app.post("/invitations/redeem")
def redeem_invitation(redeem: InvitationRedeem):
    invitation = invitations.get(redeem.invitation_id)
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")

    if invitation["invitee_email"] != redeem.email:
        raise HTTPException(status_code=400, detail="Email does not match invitation")

    if invitation["status"] != "pending":
        raise HTTPException(status_code=400, detail="Invitation already redeemed or expired")

    invitation["status"] = "redeemed"

    team_id = invitation["team_id"]
    if redeem.email not in team_memberships[team_id]:
        team_memberships[team_id].append(redeem.email)

    if redeem.email not in user_teams:
        user_teams[redeem.email] = []

    if team_id not in user_teams[redeem.email]:
        user_teams[redeem.email].append(team_id)

    return {
        "invitation_id": invitation["id"],
        "team_id": team_id,
        "email": redeem.email,
        "status": "redeemed",
    }


@app.get("/teams/{team_id}/members")
def get_team_members(team_id: str):
    if team_id not in teams:
        raise HTTPException(status_code=404, detail="Team not found")

    return {
        "team_id": team_id,
        "members": team_memberships.get(team_id, []),
    }


@app.get("/users/{email}/teams")
def get_user_teams(email: str):
    if email not in users:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "email": email,
        "team_ids": user_teams.get(email, []),
    }