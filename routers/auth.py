from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.status import HTTP_302_FOUND

from database import databaseConfig
from utils.security import hash_password, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="templates")


# ─────────────────────────────────────────
# GET /  — Render login/register page
# ─────────────────────────────────────────
@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "error":      None,
        "success":    None,
        "active_tab": "login"
    })


# ─────────────────────────────────────────
# POST /login  — Authenticate user
# ─────────────────────────────────────────
@router.post("/login", response_class=HTMLResponse)
async def login(
    request:  Request,
    username: str = Form(...),
    password: str = Form(...)
):
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT id, username, password_hash, role FROM users WHERE username = %s",
            (username.strip().lower(),)
        )
        user = cursor.fetchone()

        # Invalid username
        if not user:
            return templates.TemplateResponse("index.html", {
                "request":    request,
                "error":      "Invalid username or password.",
                "success":    None,
                "active_tab": "login"
            }, status_code=401)

        # Wrong password
        if not verify_password(password, user["password_hash"]):
            return templates.TemplateResponse("index.html", {
                "request":    request,
                "error":      "Invalid username or password.",
                "success":    None,
                "active_tab": "login"
            }, status_code=401)

        # Success — set session cookie and redirect by role
        role = user["role"]
        redirect_url = "/admin/dashboard" if role == "admin" else "/user/dashboard"

        response = RedirectResponse(url=redirect_url, status_code=HTTP_302_FOUND)

        # Simple signed session (use itsdangerous or JWT in production)
        response.set_cookie(
            key="user_id",
            value=str(user["id"]),
            httponly=True,    # JS cannot read this cookie
            samesite="lax",
            max_age=60 * 60 * 8  # 8 hours
        )
        response.set_cookie(
            key="role",
            value=role,
            httponly=True,
            samesite="lax",
            max_age=60 * 60 * 8
        )

        return response

    finally:
        cursor.close()
        conn.close()


# ─────────────────────────────────────────
# POST /register  — Create new user account
# ─────────────────────────────────────────
@router.post("/register", response_class=HTMLResponse)
async def register(
    request:          Request,
    first_name:       str = Form(...),
    last_name:        str = Form(...),
    email:            str = Form(...),
    username:         str = Form(...),
    password:         str = Form(...),
    confirm_password: str = Form(...)
):
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    def error(msg):
        return templates.TemplateResponse("index.html", {
            "request":    request,
            "error":      msg,
            "success":    None,
            "active_tab": "register"
        }, status_code=400)

    try:
        # ── Server-side validations ──

        if len(username.strip()) < 3:
            return error("Username must be at least 3 characters.")

        if not username.replace('_', '').isalnum():
            return error("Username can only contain letters, numbers, and underscores.")

        if len(password) < 8:
            return error("Password must be at least 8 characters.")

        if password != confirm_password:
            return error("Passwords do not match.")

        # ── Check duplicates ──
        cursor.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username.strip().lower(), email.strip().lower())
        )
        existing = cursor.fetchone()

        if existing:
            return error("Username or email is already registered.")

        # ── Insert new user ──
        cursor.execute(
            """
            INSERT INTO users
                (first_name, last_name, email, username, password_hash, role, created_at)
            VALUES
                (%s, %s, %s, %s, %s, 'user', NOW())
            """,
            (
                first_name.strip(),
                last_name.strip(),
                email.strip().lower(),
                username.strip().lower(),
                hash_password(password)
            )
        )
        conn.commit()

        # ── Redirect back to login tab with success message ──
        return templates.TemplateResponse("index.html", {
            "request":    request,
            "error":      None,
            "success":    "Account created successfully! Please login.",
            "active_tab": "login"
        })

    except Exception as e:
        conn.rollback()
        return error(f"Something went wrong. Please try again.")

    finally:
        cursor.close()
        conn.close()


# ─────────────────────────────────────────
# GET /logout  — Clear session and redirect
# ─────────────────────────────────────────
@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/", status_code=HTTP_302_FOUND)
    response.delete_cookie("user_id")
    response.delete_cookie("role")
    return response