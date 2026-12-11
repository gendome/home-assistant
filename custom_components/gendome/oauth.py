"""OAuth implementations used by the Gendome integration."""

from __future__ import annotations

import base64
import hashlib
import secrets
from http import HTTPStatus
from typing import TYPE_CHECKING, Any

from aiohttp import ClientError
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers import config_entry_oauth2_flow
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .const import (
    AUTHORIZE_URL,
    PUBLIC_OAUTH_CLIENT_ID,
    PUBLIC_OAUTH_IMPLEMENTATION,
    TOKEN_URL,
)

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant


class GendomePublicOAuth2Implementation(
    config_entry_oauth2_flow.LocalOAuth2Implementation
):
    """Authorization Code implementation for the public Gendome PKCE client."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Create a flow-scoped implementation and its PKCE verifier."""
        super().__init__(
            hass,
            PUBLIC_OAUTH_IMPLEMENTATION,
            PUBLIC_OAUTH_CLIENT_ID,
            "",
            AUTHORIZE_URL,
            TOKEN_URL,
        )
        # 96 random bytes encode to 128 URL-safe characters, which is within
        # RFC 7636's required 43..128 character verifier range.
        self.code_verifier = secrets.token_urlsafe(96)

    @property
    def name(self) -> str:
        """Return the user-facing implementation name."""
        return "Gendome"

    @property
    def extra_authorize_data(self) -> dict[str, str]:
        """Add the S256 PKCE challenge to the authorization request."""
        digest = hashlib.sha256(self.code_verifier.encode("ascii")).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
        return {
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }

    @property
    def extra_token_resolve_data(self) -> dict[str, str]:
        """Add the matching PKCE verifier to the authorization-code exchange."""
        return {"code_verifier": self.code_verifier}

    async def _async_refresh_token(self, token: dict[str, Any]) -> dict[str, Any]:
        """Request fresh tokens or hand invalid grants to the reauth flow."""
        refresh_token = token.get("refresh_token")
        if not refresh_token:
            raise ConfigEntryAuthFailed(
                "Gendome authorization is missing. Reconnect Gendome."
            )

        # Older HA versions discard the OAuth error code when raising for HTTP 400.
        session = async_get_clientsession(self.hass)
        async with session.post(
            self.token_url,
            data={
                "grant_type": "refresh_token",
                "client_id": self.client_id,
                "refresh_token": refresh_token,
            },
            allow_redirects=False,
        ) as response:
            if response.status not in (HTTPStatus.OK, HTTPStatus.BAD_REQUEST):
                response.raise_for_status()
                raise ClientError("Unexpected Gendome token endpoint response")

            try:
                payload = await response.json(content_type=None)
            except ValueError as err:
                response.raise_for_status()
                raise ClientError("Invalid Gendome token endpoint response") from err
            if isinstance(payload, dict) and (
                payload.get("error") == "invalid_grant"
                or payload.get("message") == "刷新令牌已过期，请重新登录"
            ):
                raise ConfigEntryAuthFailed(
                    "Gendome authorization expired. Reconnect Gendome."
                )
            response.raise_for_status()
            if (
                not isinstance(payload, dict)
                or not payload.get("access_token")
                or "expires_in" not in payload
            ):
                raise ClientError("Incomplete Gendome token endpoint response")
            return {**token, **payload}


def create_public_oauth2_implementation(
    hass: HomeAssistant,
) -> GendomePublicOAuth2Implementation:
    """Create a fresh public implementation for a config or refresh flow."""
    return GendomePublicOAuth2Implementation(hass)


async def async_get_entry_oauth2_implementation(
    hass: HomeAssistant, entry: ConfigEntry
) -> config_entry_oauth2_flow.AbstractOAuth2Implementation:
    """Return Gendome's production public OAuth implementation."""
    return create_public_oauth2_implementation(hass)
