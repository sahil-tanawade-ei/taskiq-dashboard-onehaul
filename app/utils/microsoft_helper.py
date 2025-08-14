import secrets

import httpx
from msal import ConfidentialClientApplication

from app.core.config import settings

microsoft_settings = settings.microsoft

class MicrosoftHelper:
    def __init__(self):
        self.client_id = microsoft_settings.MS_CLIENT_ID
        self.client_secret = microsoft_settings.MS_CLIENT_SECRET
        self.redirect_uri = microsoft_settings.MS_REDIRECT_URI
        self.authority = "https://login.microsoftonline.com/common"
        self.scopes = ["User.Read"]

        self.app = ConfidentialClientApplication(
            self.client_id,
            authority=self.authority,
            client_credential=self.client_secret,
        )

    def get_microsoft_login_url(self, email: str, state: str = None) -> str:
        if not state:
            state = secrets.token_hex(16)

        query_params = {
            "client_id": self.client_id,
            "response_type": "code",
            "redirect_uri": self.redirect_uri,
            "response_mode": "query",
            "scope": "User.Read",
            "state": state,
            "login_hint": email
        }

        query_str = "&".join(f"{k}={v}" for k, v in query_params.items())
        return f"{self.authority}/oauth2/v2.0/authorize?{query_str}"

    def exchange_code_for_token(self, code: str) -> str:
        result = self.app.acquire_token_by_authorization_code(
            code,
            scopes=self.scopes,
            redirect_uri=self.redirect_uri,
        )
        if "access_token" not in result:
            raise Exception(f"Token exchange failed: {result.get('error_description')}")
        return result["access_token"]

    async def get_user_email(self, access_token: str) -> str:
        headers = {"Authorization": f"Bearer {access_token}"}
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get("https://graph.microsoft.com/v1.0/me", headers=headers)

        if resp.status_code != 200:
            raise Exception(f"Failed to fetch user info: {resp.status_code}")
        data = resp.json()
        return data.get("mail") or data.get("userPrincipalName")
