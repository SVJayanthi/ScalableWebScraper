from src.app.config import Settings


def test_settings_load_from_env(monkeypatch):
    monkeypatch.setenv("LOGIN_PAGE_URL", "https://example.com/login")
    monkeypatch.setenv("BASE_URL", "https://example.com/")
    monkeypatch.setenv("TARGET_URL", "https://example.com/forum/tag-1.html")
    monkeypatch.setenv("USERNAME", "user")
    monkeypatch.setenv("PASSWORD", "pass")
    monkeypatch.setenv("EMAIL_CODE", "123456")

    s = Settings()

    assert str(s.LOGIN_PAGE_URL) == "https://example.com/login"
    assert str(s.BASE_URL) == "https://example.com/"
    assert str(s.TARGET_URL) == "https://example.com/forum/tag-1.html"
    assert s.USERNAME == "user"
    assert s.PASSWORD.get_secret_value() == "pass"
    assert s.EMAIL_CODE == "123456"

