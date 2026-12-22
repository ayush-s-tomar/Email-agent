"""Decides who may use the dashboard. Pure functions so they are easy to test."""
import hmac


def access_state(demo_mode: bool, app_password: str, is_local: bool) -> str:
    """Return 'open', 'password' or 'blocked'.

    Demo mode only shows fictional sample mail, so it is always open.
    A real inbox needs a password unless the app runs on this computer.
    """
    if demo_mode:
        return "open"
    if app_password:
        return "password"
    return "open" if is_local else "blocked"


def password_ok(entered: str, expected: str) -> bool:
    if not expected:
        return False
    return hmac.compare_digest(entered.encode("utf-8"), expected.encode("utf-8"))
