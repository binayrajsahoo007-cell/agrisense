"""Username/password login and per-farmer history (SQLite)."""
import contextlib, hashlib, hmac, os, secrets, sqlite3, time
import streamlit as st

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")
MAX_FAILS, LOCK_SECONDS = 5, 300


@contextlib.contextmanager
def _db():
    con = sqlite3.connect(DB, timeout=10)
    try:
        with con:  # commits, or rolls back on error
            con.execute("""CREATE TABLE IF NOT EXISTS users(
                username TEXT PRIMARY KEY, salt BLOB, pw_hash BLOB,
                fails INTEGER DEFAULT 0, locked_until REAL DEFAULT 0)""")
            con.execute("""CREATE TABLE IF NOT EXISTS history(
                id INTEGER PRIMARY KEY, username TEXT, at TEXT DEFAULT (datetime('now','localtime')),
                feature TEXT, details TEXT)""")
            yield con
    finally:
        con.close()


def _hash(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)


def sign_up(username, password):
    username = username.strip().lower()
    if len(username) < 3 or len(password) < 8:
        return "Username needs 3+ characters and password 8+ characters."
    salt = secrets.token_bytes(16)
    try:
        with _db() as con:
            con.execute("INSERT INTO users(username, salt, pw_hash) VALUES (?,?,?)",
                        (username, salt, _hash(password, salt)))
    except sqlite3.IntegrityError:
        return "That username is already taken."
    return None


def log_in(username, password):
    username = username.strip().lower()
    with _db() as con:
        row = con.execute("SELECT salt, pw_hash, fails, locked_until FROM users WHERE username=?",
                          (username,)).fetchone()
        if not row:
            return "Wrong username or password."
        salt, pw_hash, fails, locked_until = row
        if time.time() < locked_until:
            return "Too many wrong attempts. Try again in a few minutes."
        if not hmac.compare_digest(pw_hash, _hash(password, salt)):
            fails += 1
            lock = time.time() + LOCK_SECONDS if fails >= MAX_FAILS else 0
            con.execute("UPDATE users SET fails=?, locked_until=? WHERE username=?",
                        (0 if lock else fails, lock, username))
            return "Wrong username or password."
        con.execute("UPDATE users SET fails=0, locked_until=0 WHERE username=?", (username,))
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
        with _db() as con:
            con.execute("INSERT INTO history(username, feature, details) VALUES (?,?,?)",
                        (user, feature, details))


def get_history(username):
    with _db() as con:
        return con.execute("SELECT at, feature, details FROM history WHERE username=? ORDER BY id DESC",
                           (username,)).fetchall()


def clear_history(username):
    with _db() as con:
        con.execute("DELETE FROM history WHERE username=?", (username,))
