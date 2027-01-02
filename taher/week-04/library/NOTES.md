# Week 4 notes

## ج4-1: `python manage.py check --deploy`

Run with `DEBUG=False`.

**Fixed** in `config/settings.py` (they apply when `DEBUG` is off):

| Warning | Setting |
|---|---|
| security.W004, no HSTS | `SECURE_HSTS_SECONDS = 3600` |
| security.W008, no HTTPS redirect | `SECURE_SSL_REDIRECT = True` |
| security.W012, session cookie sent over HTTP | `SESSION_COOKIE_SECURE = True` |
| security.W016, CSRF cookie sent over HTTP | `CSRF_COOKIE_SECURE = True` |
| security.W009 / W018, weak key or debug on | key and `DEBUG` come from `.env`, `DEBUG` is `False` by default |

**Left on purpose:**

- `security.W005` (HSTS for subdomains) and `security.W021` (HSTS preload):
  both affect a whole domain and are very hard to undo. There is no real domain
  yet.
