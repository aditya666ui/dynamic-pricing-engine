"""Authentication helpers.

For SWA + Azure Functions, SWA will forward a header `x-ms-client-principal`.
This module decodes that header to extract roles and user id. For local
development it supports a mock user via environment variables.
"""
import os
import base64
import json
import time
from typing import Dict, Any, Optional
import jwt as pyjwt
import requests
from threading import Lock

# Simple in-memory JWKS cache
_JWKS_CACHE: Optional[Dict[str, Any]] = None
_JWKS_CACHE_AT: float = 0.0
_JWKS_TTL: int = 300  # seconds
_JWKS_LOCK = Lock()


def get_principal_from_header(header_value: str | None) -> Dict[str, Any]:
    if header_value:
        try:
            # The header is base64-encoded JSON
            decoded = base64.b64decode(header_value).decode('utf-8')
            principal = json.loads(decoded)
            return principal
        except Exception:
            return {}

    # Local mock
    mock_user = os.getenv('MOCK_USER')
    if mock_user:
        try:
            return json.loads(mock_user)
        except Exception:
            return {}

    return {}


def has_role(principal: Dict[str, Any], role: str) -> bool:
    roles = principal.get('roles') or principal.get('userRoles') or []
    return role in roles


def _fetch_jwks(jwks_url: str) -> Dict[str, Any]:
    global _JWKS_CACHE, _JWKS_CACHE_AT
    with _JWKS_LOCK:
        now = time.time()
        if _JWKS_CACHE and (now - _JWKS_CACHE_AT) < _JWKS_TTL:
            return _JWKS_CACHE
        resp = requests.get(jwks_url, timeout=5)
        resp.raise_for_status()
        jwks = resp.json()
        _JWKS_CACHE = jwks
        _JWKS_CACHE_AT = now
        return jwks


def _find_jwk_for_kid(jwks: Dict[str, Any], kid: Optional[str]) -> Optional[Dict[str, Any]]:
    keys = jwks.get('keys', [])
    if not keys:
        return None
    if kid:
        for k in keys:
            if k.get('kid') == kid:
                return k
    # fallback to first key
    return keys[0]


def parse_jwt_token(token: str, jwks_url: str | None = None, audience: Optional[str] = None, issuer: Optional[str] = None) -> Dict[str, Any]:
    """Parse and optionally verify a JWT token. If jwks_url is provided the
    token signature will be verified against the JWKS keys. Otherwise this
    returns unverified claims (useful for local development).

    Returns an empty dict on error.
    """
    try:
        if jwks_url:
            # get unverified header to find the kid
            header = pyjwt.get_unverified_header(token)
            kid = header.get('kid')
            jwks = _fetch_jwks(jwks_url)
            jwk_dict = _find_jwk_for_kid(jwks, kid)
            if not jwk_dict:
                return {}
            # Import jwcrypto lazily so it's optional for local dev
            from jwcrypto import jwk as jwcrypto_jwk
            jw = jwcrypto_jwk.JWK.from_json(json.dumps(jwk_dict))
            # export PEM public key
            pem = jw.export_to_pem(public_key=True, password=None)
            # verify signature and return claims
            claims = pyjwt.decode(token, pem, algorithms=[jwk_dict.get('alg', 'RS256')], audience=audience, issuer=issuer)
            return claims

        # no jwks_url: return decoded claims without signature verification
        return pyjwt.decode(token, options={"verify_signature": False})
    except Exception:
        return {}


def get_principal_from_headers(headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Extract principal information from headers.

    Order of precedence:
      1. `x-ms-client-principal` (base64-encoded JSON used by Azure / SWA)
      2. `Authorization: Bearer <token>` with optional JWKS verification using JWKS_URL env var
      3. `MOCK_USER` env var for local development

    Returns a claims dict or empty dict on failure.
    """
    headers = headers or {}
    # x-ms-client-principal takes precedence
    xms = headers.get('x-ms-client-principal') or headers.get('X-MS-Client-Principal')
    if xms:
        try:
            decoded = base64.b64decode(xms).decode('utf-8')
            return json.loads(decoded)
        except Exception:
            pass

    # Authorization header (Bearer token)
    auth_hdr = headers.get('authorization') or headers.get('Authorization')
    if auth_hdr and auth_hdr.lower().startswith('bearer '):
        token = auth_hdr.split(None, 1)[1]
        jwks_url = os.getenv('JWKS_URL')
        audience = os.getenv('JWT_AUDIENCE')
        issuer = os.getenv('JWT_ISSUER')
        claims = parse_jwt_token(token, jwks_url=jwks_url, audience=audience, issuer=issuer)
        if claims:
            # normalize roles field
            roles = claims.get('roles') or claims.get('role') or claims.get('groups') or []
            if isinstance(roles, str):
                try:
                    roles = json.loads(roles)
                except Exception:
                    roles = [roles]
            claims['roles'] = roles
            # map common fields
            if 'sub' in claims and 'userId' not in claims:
                claims['userId'] = claims.get('sub')
            if 'name' not in claims and 'preferred_username' in claims:
                claims['name'] = claims.get('preferred_username')
            return claims

    # Fallback to MOCK_USER
    mock_user = os.getenv('MOCK_USER')
    if mock_user:
        try:
            return json.loads(mock_user)
        except Exception:
            return {}

    return {}
