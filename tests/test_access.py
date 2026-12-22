from access import access_state, password_ok


def test_demo_is_always_open():
    assert access_state(True, "", False) == "open"


def test_real_inbox_on_public_host_is_blocked_without_password():
    assert access_state(False, "", False) == "blocked"


def test_real_inbox_needs_password_when_set():
    assert access_state(False, "secret", False) == "password"
    assert access_state(False, "secret", True) == "password"


def test_real_inbox_is_open_locally_without_password():
    assert access_state(False, "", True) == "open"


def test_password_check():
    assert password_ok("secret", "secret")
    assert not password_ok("wrong", "secret")
    assert not password_ok("", "")
