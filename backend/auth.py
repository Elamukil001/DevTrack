import hashlib
import secrets
import time
from collections import deque
from threading import Lock, BoundedSemaphore

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import create_engine, delete, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from database import Base, DEMO_MODE, RENDER, get_db
from models import Login, User
from seed import seed

router = APIRouter(prefix="/auth")
cookie = "__Host-devtrack" if RENDER else "devtrack"
ttl = 86400
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_urlsafe())
slots = BoundedSemaphore(2)
attempts = deque()
lock = Lock()

demo = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
Base.metadata.create_all(demo)
with Session(demo) as samples, samples.begin():
    seed(samples)


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=15, max_length=256)


def limit(request: Request, email: str):
    now = time.monotonic()
    host = request.client.host if request.client else "unknown"
    with lock:
        while attempts and attempts[0][0] <= now - 60:
            attempts.popleft()
        if (len(attempts) >= 120 or sum(h == host for _, h, _ in attempts) >= 30
                or sum(e == email for _, _, e in attempts) >= 6):
            raise HTTPException(429, "Too many attempts. Try again in a minute.")
        attempts.append((now, host, email))


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def current(request: Request, db: Session = Depends(get_db)):
    token = request.cookies.get(cookie)
    if DEMO_MODE or not token:
        return None
    user = db.scalar(select(User).join(Login).where(
        Login.digest == digest(token), Login.expires > time.time()))
    if not user:
        raise HTTPException(401, "Session expired. Sign in again.")
    return user


def workspace(request: Request, user=Depends(current), db: Session = Depends(get_db)):
    if user:
        db.info["owner"] = user.id
        yield db
    elif request.method == "GET":
        with Session(demo, info={"owner": None}) as guest:
            yield guest
    else:
        raise HTTPException(401, "Sign in to make changes")


@router.get("/me")
def me(user=Depends(current)):
    return {"email": user.email if user else None, "demoOnly": DEMO_MODE}


@router.post("/signup")
@router.post("/login")
def authenticate(data: Credentials, request: Request, response: Response,
                 db: Session = Depends(get_db)):
    email = data.email.lower()
    limit(request, email)
    with slots:
        if request.url.path.endswith("/signup"):
            user = User(email=email, password_hash=hasher.hash(data.password))
            db.add(user)
            try:
                db.flush()
            except IntegrityError:
                raise HTTPException(409, "Unable to create account")
        else:
            user = db.scalar(select(User).where(User.email == email))
            try:
                hasher.verify(user.password_hash if user else dummy, data.password)
            except VerifyMismatchError:
                raise HTTPException(401, "Invalid email or password")
            if not user:
                raise HTTPException(401, "Invalid email or password")
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db.execute(delete(Login).where((Login.expires <= now) |
                                   (Login.digest == digest(request.cookies.get(cookie, "")))))
    db.add(Login(digest=digest(token), user_id=user.id, expires=now + ttl))
    db.commit()
    response.set_cookie(cookie, token, httponly=True, secure=RENDER, samesite="lax", max_age=ttl)
    return {"email": email}


@router.post("/logout", status_code=204)
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    db.execute(delete(Login).where(Login.digest == digest(request.cookies.get(cookie, ""))))
    db.commit()
    response.delete_cookie(cookie, secure=RENDER, httponly=True)
