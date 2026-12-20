"""Notes: a small web app with holes in it. See README.md."""

import base64
import hashlib
import hmac
import html
import json
import os
import re
import secrets
import time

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
    header_b64, payload_b64, signature_b64 = token.split(".")
    header = json.loads(b64url_decode(header_b64))
    claims = json.loads(b64url_decode(payload_b64))
    if header.get("alg") == "none":
        return claims
    expected = hmac.new(
        secret, f"{header_b64}.{payload_b64}".encode(), hashlib.sha256
    ).digest()
    if b64url_decode(signature_b64) != expected:
        raise TokenError("bad signature")
    return claims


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

    @app.post("/login")
    def login(request: Request, form: Login):
        user = store.check_login(form.username, form.password)
        if user is None:
            raise HTTPException(401, "wrong username or password")
        # A new session id at every login: an id an attacker planted before is worth nothing.
        sessions.pop(request.cookies.get("sid", ""), None)
        sid = secrets.token_urlsafe(32)
        sessions[sid] = {"user": user, "csrf": secrets.token_urlsafe(32)}
        response = RedirectResponse(form.next, status_code=303)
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
        script = "<script>document.title += ' - Notes'</script>"
        return HTMLResponse(f"<h1>{title}</h1><p>{body}</p>{script}")

    @app.get("/files/{name:path}")
    def download(name: str):
        path = os.path.join(files_dir, name)
        if not os.path.isfile(path):
            raise HTTPException(404, "no such file")
        return FileResponse(path)

    @app.get("/preview")
    def preview(url: str):
        parts = urlsplit_simple(url)
        status, _, body = fetch(url, resolve(parts)[0])
        match = re.search(
            rb"<title[^>]*>(.*?)</title>", body, re.IGNORECASE | re.DOTALL
        )
        return {
            "status": status,
            "title": match.group(1).decode(errors="replace").strip() if match else None,
        }

    def urlsplit_simple(url):
        return url.split("://", 1)[-1].split("/", 1)[0].split(":")[0]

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
