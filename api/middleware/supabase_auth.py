"""Supabase JWT authentication middleware for FastAPI."""

from __future__ import annotations

import logging
import os
from typing import Iterable

import httpx
import jwt
from fastapi import status
from fastapi.responses import JSONResponse
from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)


class SupabaseJWTMiddleware(BaseHTTPMiddleware):
    """Validate Supabase access tokens for protected API routes."""

    def __init__(self, app, public_paths: Iterable[str] | None = None):
        super().__init__(app)
        self.public_paths = tuple(public_paths or ())
        self.supabase_url = self._clean_env("SUPABASE_URL").rstrip("/")
        self.jwt_audience = self._clean_env("SUPABASE_JWT_AUDIENCE", "authenticated")
        self.supabase_publishable_key = self._clean_env("SUPABASE_PUBLISHABLE_KEY") or self._clean_env(
            "SUPABASE_ANON_KEY"
        )
        self.jwt_issuer = f"{self.supabase_url}/auth/v1" if self.supabase_url else ""
        self._enabled = bool(self.supabase_url)
        self._jwk_client = (
            PyJWKClient(f"{self.jwt_issuer}/.well-known/jwks.json")
            if self._enabled
            else None
        )

        if self._enabled:
            logger.info("Supabase JWT middleware enabled for protected API routes")
        else:
            logger.warning(
                "Supabase JWT middleware is disabled because SUPABASE_URL is not configured"
            )

    async def dispatch(self, request: Request, call_next) -> Response:
        if not self._enabled or request.method == "OPTIONS":
            return await call_next(request)

        if self._is_public_path(request.url.path):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return self._unauthorized("Missing bearer token")

        token = auth_header.removeprefix("Bearer ").strip()
        if not token:
            return self._unauthorized("Missing bearer token")

        payload = None

        try:
            payload = self._verify_with_jwks(token)
        except InvalidTokenError as exc:
            logger.warning("Supabase JWT validation failed: %s", exc)
        except Exception as exc:
            # Some projects use symmetric signing and won't expose usable JWKS keys.
            logger.info("JWKS validation path failed, trying Supabase Auth API fallback: %s", exc)

        if payload is None:
            try:
                payload = await self._verify_with_supabase_auth_api(token)
            except Exception as exc:
                logger.error("Supabase auth fallback failed: %s", exc, exc_info=True)
                return self._unauthorized("Invalid or expired token")

        if payload is None:
            return self._unauthorized("Invalid or expired token")

        request.state.user = payload
        return await call_next(request)

    def _verify_with_jwks(self, token: str) -> dict:
        signing_key = self._jwk_client.get_signing_key_from_jwt(token)
        return jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=self.jwt_audience,
            issuer=self.jwt_issuer,
            options={"require": ["exp", "iat", "sub"]},
        )

    async def _verify_with_supabase_auth_api(self, token: str) -> dict | None:
        if not self.supabase_publishable_key:
            return None

        async with httpx.AsyncClient(timeout=6.0) as client:
            response = await client.get(
                f"{self.supabase_url}/auth/v1/user",
                headers={
                    "Authorization": f"Bearer {token}",
                    "apikey": self.supabase_publishable_key,
                },
            )

        if response.status_code == status.HTTP_200_OK:
            return response.json()

        if response.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
            return None

        logger.warning(
            "Supabase Auth API returned status %s during token verification",
            response.status_code,
        )
        return None

    def _is_public_path(self, path: str) -> bool:
        return any(path == public or path.startswith(f"{public}/") for public in self.public_paths)

    @staticmethod
    def _clean_env(name: str, default: str = "") -> str:
        return os.getenv(name, default).strip()

    @staticmethod
    def _unauthorized(detail: str) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={"detail": detail},
        )
