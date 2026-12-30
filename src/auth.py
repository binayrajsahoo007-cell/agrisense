"""Username/password login and per-farmer history (Supabase)."""
import hashlib, hmac, secrets, time
from datetime import datetime, timedelta, timezone

import streamlit as st
from supabase import create_client

MAX_FAILS, LOCK_SECONDS = 5, 300
IST = timezone(timedelta(hours=5, minutes=30))


@st.cache_resource
def _db():
    # the secret key stays on the server, in Streamlit secrets; never put it in the code
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_SECRET_KEY"])


def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def _find(username):
    rows = _db().table("app_users").select("*").eq("username", username).execute().data
    return rows[0] if rows else None


def sign_up(username, password):
    username = username.strip().lower()
    if len(username) < 3 or len(password) < 8:
        return "Username needs 3+ characters and password 8+ characters."
    if _find(username):
        return "That username is already taken."
    salt = secrets.token_bytes(16)
    _db().table("app_users").insert(
        {"username": username, "salt": salt.hex(), "pw_hash": _hash(password, salt)}).execute()
    return None


def log_in(username, password):
    username = username.strip().lower()
    row = _find(username)
    if not row:
        return "Wrong username or password."
    if time.time() < row["locked_until"]:
        return "Too many wrong attempts. Try again in a few minutes."
    users = _db().table("app_users")
    if not hmac.compare_digest(row["pw_hash"], _hash(password, bytes.fromhex(row["salt"]))):
        fails = row["fails"] + 1
        lock = time.time() + LOCK_SECONDS if fails >= MAX_FAILS else 0
        users.update({"fails": 0 if lock else fails, "locked_until": lock}).eq("username", username).execute()
        return "Wrong username or password."
    users.update({"fails": 0, "locked_until": 0}).eq("username", username).execute()
    st.session_state["user"] = username
    return None


def require_login():
    """Call after st.set_page_config on every page. Stops the page until logged in."""
    user = st.session_state.get("user")
    if user:
        st.sidebar.caption(f"Logged in as {user}")
        if st.sidebar.button("Log out"):
            st.session_state.clear()
            st.rerun()
        return user

    st.title("AgriSense")
    login_tab, signup_tab = st.tabs(["Log in", "Create account"])
    with login_tab, st.form("login"):
        u = st.text_input("Username")
        p = st.text_input("Password", type="password")
        if st.form_submit_button("Log in"):
            err = log_in(u, p)
            if err:
                st.error(err)
            else:
                st.rerun()
    with signup_tab, st.form("signup", clear_on_submit=True):
        u = st.text_input("Choose a username")
        p = st.text_input("Choose a password", type="password")
        if st.form_submit_button("Create account"):
            err = sign_up(u, p)
            if err:
                st.error(err)
            else:
                st.success("Account created. Now open the Log in tab.")
    st.stop()


def save_history(feature, details):
    user = st.session_state.get("user")
    if user:
        _db().table("history").insert(
            {"username": user, "feature": feature, "details": details}).execute()


def get_history(username):
    rows = (_db().table("history").select("at, feature, details")
            .eq("username", username).order("id", desc=True).execute().data)
    return [(datetime.fromisoformat(r["at"]).astimezone(IST).strftime("%d %b %Y, %H:%M"),
             r["feature"], r["details"]) for r in rows]


def clear_history(username):
    _db().table("history").delete().eq("username", username).execute()
