"""Notes: a small web app with holes in it. See README.md."""

import base64
import hashlib
import hmac
import html
import ipaddress
import json
import re
import secrets
import time
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    JSONResponse,
    RedirectResponse,
    Response,
)
from pydantic import BaseModel

ORIGIN = "https://notes.example"
API_AUDIENCE = "notes-api"
LEEWAY = 30


def b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def b64url_decode(text):
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def issue_token(user_id, secret, now):
    """A JWT for the API, signed with HS256, valid for 15 minutes."""
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    claims = {
        "iss": ORIGIN,
        "aud": API_AUDIENCE,
        "sub": str(user_id),
        "iat": int(now),
        "exp": int(now) + 900,
    }
    payload = b64url(json.dumps(claims).encode())
    signature = hmac.new(
        secret, f"{header}.{payload}".encode(), hashlib.sha256
    ).digest()
    return f"{header}.{payload}.{b64url(signature)}"


class Login(BaseModel):
    username: str
    password: str
    next: str = "/"


class NewNote(BaseModel):
    title: str
    body: str


class TokenError(Exception):
    pass


def verify_token(token, secret, now):
    """The token's claims, or TokenError."""
    try:
        header_b64, payload_b64, signature_b64 = token.split(".")
        header = json.loads(b64url_decode(header_b64))
        claims = json.loads(b64url_decode(payload_b64))
        signature = b64url_decode(signature_b64)
    except ValueError as error:
        raise TokenError("malformed token") from error
    if not isinstance(header, dict) or not isinstance(claims, dict):
        raise TokenError("malformed token")
    # The server decides the algorithm, never the token: "none", HS512 or RS256 are refused.
    if (
        header.get("alg") != "HS256"
        or header.get("typ", "JWT") != "JWT"
        or "crit" in header
    ):
        raise TokenError("unexpected header")
    expected = hmac.new(
        secret, f"{header_b64}.{payload_b64}".encode(), hashlib.sha256
    ).digest()
    if not hmac.compare_digest(signature, expected):
        raise TokenError("bad signature")
    audience = claims.get("aud")
    audiences = audience if isinstance(audience, list) else [audience]
    if claims.get("iss") != ORIGIN or API_AUDIENCE not in audiences:
        raise TokenError("wrong issuer or audience")
    exp = claims.get("exp")
    if type(exp) is not int or now > exp + LEEWAY:
        raise TokenError("expired")
    nbf = claims.get("nbf")
    if nbf is not None and (type(nbf) is not int or now < nbf - LEEWAY):
        raise TokenError("not valid yet")
    if not isinstance(claims.get("sub"), str):
        raise TokenError("no subject")
    return claims


def safe_next(target):
    """A redirect target on this site only: a path that starts with one slash."""
    if (
        not target
        or not target.startswith("/")
        or target.startswith("//")
        or "\\" in target
    ):
        return "/"
    if any(ord(c) < 32 for c in target) or urlsplit(target).netloc:
        return "/"
    return target


def public_address(ip):
    """Whether an address is on the public internet: not private, loopback, link-local or reserved."""
    address = ipaddress.ip_address(ip)
    if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
        address = address.ipv4_mapped
    return address.is_global and not address.is_multicast


def create_app(store, *, files_dir, secret, resolve=None, fetch=None, clock=time.time):
    """The app. `resolve(host)` returns the host's IP addresses; `fetch(url, ip)` returns
    `(status, headers, body)` from that address, without following redirects."""
    app = FastAPI()
    sessions = {}

    def session_of(request):
        return sessions.get(request.cookies.get("sid", ""))

    def user_of(request):
        session = session_of(request)
        if session is None:
            raise HTTPException(401, "log in first")
        return session["user"]

    @app.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers["Strict-Transport-Security"] = (
            "max-age=63072000; includeSubDomains"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        if "Content-Security-Policy" not in response.headers:
            response.headers["Content-Security-Policy"] = (
                "default-src 'none'; frame-ancestors 'none'"
            )
        return response

    @app.post("/login")
    def login(request: Request, form: Login):
        user = store.check_login(form.username, form.password)
        if user is None:
            raise HTTPException(401, "wrong username or password")
        # A new session id at every login: an id an attacker planted before is worth nothing.
        sessions.pop(request.cookies.get("sid", ""), None)
        sid = secrets.token_urlsafe(32)
        sessions[sid] = {"user": user, "csrf": secrets.token_urlsafe(32)}
        response = RedirectResponse(safe_next(form.next), status_code=303)
        response.set_cookie(
            "sid", sid, httponly=True, secure=True, samesite="lax", path="/"
        )
        return response

    @app.post("/logout")
    def logout(request: Request):
        sessions.pop(request.cookies.get("sid", ""), None)
        response = Response(status_code=204)
        response.delete_cookie("sid", path="/")
        return response

    @app.get("/me")
    def me(request: Request):
        session = session_of(request)
        if session is None:
            raise HTTPException(401, "log in first")
        return {"user": session["user"], "csrf": session["csrf"]}

    @app.post("/notes", status_code=201)
    def add_note(request: Request, note: NewNote):
        user = user_of(request)
        session = session_of(request)
        origin = request.headers.get("origin")
        token = request.headers.get("x-csrf-token", "")
        if (origin is not None and origin != ORIGIN) or not hmac.compare_digest(
            token, session["csrf"]
        ):
            raise HTTPException(403, "cross-site request refused")
        return {"id": store.add_note(user, note.title, note.body)}

    @app.get("/notes")
    def search_notes(request: Request, q: str = ""):
        user = user_of(request)
        pattern = "%" + re.sub(r"([\\%_])", r"\\\1", q) + "%"
        rows = store.conn.execute(
            "SELECT id, title FROM notes WHERE owner_id = ? AND title LIKE ? ESCAPE '\\' ORDER BY id",
            (user, pattern),
        ).fetchall()
        return [dict(row) for row in rows]

    @app.get("/notes/{note_id}")
    def get_note(request: Request, note_id: int):
        user = user_of(request)
        note = store.note(note_id)
        # Someone else's note does not exist, as far as this user can tell.
        if note is None or note["owner_id"] != user:
            raise HTTPException(404, "no such note")
        return note

    @app.get("/notes/{note_id}/page", response_class=HTMLResponse)
    def note_page(request: Request, note_id: int):
        note = get_note(request, note_id)
        title = html.escape(note["title"])
        body = html.escape(note["body"]).replace("\n", "<br>")
        nonce = secrets.token_urlsafe(16)
        script = f"<script nonce=\"{nonce}\">document.title += ' - Notes'</script>"
        policy = f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'self'; img-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        return HTMLResponse(
            f"<h1>{title}</h1><p>{body}</p>{script}",
            headers={"Content-Security-Policy": policy},
        )

    @app.get("/files/{name:path}")
    def download(name: str):
        root = Path(files_dir).resolve()
        path = (root / name).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise HTTPException(404, "no such file")
        return FileResponse(
            path, filename=path.name, content_disposition_type="attachment"
        )

    @app.get("/preview")
    def preview(url: str):
        parts = urlsplit(url)
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or parts.username
            or parts.password
        ):
            raise HTTPException(400, "only http and https links")
        if parts.port not in (None, 80, 443):
            raise HTTPException(400, "only the standard ports")
        addresses = resolve(parts.hostname)
        # Every address must be public, and the fetch goes to the address checked: a second DNS
        # answer (rebinding) cannot send it somewhere else.
        if not addresses or not all(public_address(ip) for ip in addresses):
            raise HTTPException(400, "that address is not on the public internet")
        status, _, body = fetch(url, addresses[0])
        if 300 <= status < 400:
            raise HTTPException(502, "redirects are not followed")
        body = body[:100_000]
        match = re.search(
            rb"<title[^>]*>(.*?)</title>", body, re.IGNORECASE | re.DOTALL
        )
        return {
            "status": status,
            "title": match.group(1).decode(errors="replace").strip() if match else None,
        }

    @app.post("/api/token")
    def api_token(request: Request):
        return {"token": issue_token(user_of(request), secret, clock())}

    @app.get("/api/notes")
    def api_notes(request: Request):
        auth = request.headers.get("authorization", "")
        if not auth.startswith("Bearer "):
            raise HTTPException(401, "a bearer token is required")
        try:
            claims = verify_token(auth.removeprefix("Bearer "), secret, clock())
        except TokenError as error:
            raise HTTPException(401, str(error)) from error
        rows = store.conn.execute(
            "SELECT id, title FROM notes WHERE owner_id = ? ORDER BY id",
            (int(claims["sub"]),),
        )
        return JSONResponse([dict(row) for row in rows])

    return app
