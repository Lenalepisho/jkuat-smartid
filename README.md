# JKUAT Smart ID System — Django + XAMPP (MySQL)

A full Django project with **DRF Token authentication**, **role-based access**,
**student & staff ID cards**, **QR generation** and a **browser QR scanner**.

---

## 1. What you get

| Role             | Permissions                                                      |
|------------------|------------------------------------------------------------------|
| **ICT Manager**  | Full CRUD on Students & Staff, can scan QR, all admin            |
| **Registrar**    | Can scan QR, view dashboard                                      |
| **Hospital**     | Can scan QR, view dashboard                                      |
| **Dean of Students** | Can scan QR, view dashboard                                  |
| **Student**      | View own ID card + QR                                            |
| **Staff**        | View own ID card + QR                                            |

- Student ID: Name, Reg No, National ID, Course, Faculty, Year, Photo, **Valid until**
- Staff ID:   Name, National ID, **PF Number**, Department, Photo *(no expiry)*
- QR codes are auto-generated on save and embed a UUID, not personal data
- Every scan is logged (`ScanLog`) — who, when, where, success/failure

## 2. Prerequisites

1. **XAMPP** running with **Apache + MySQL** (default ports)
2. **Python 3.11+**
3. **VS Code** with the *Python* extension
4. On Windows, install MySQL client build tools so `mysqlclient` compiles:
   `pip install mysqlclient` ships wheels for most Windows/Mac. If it fails,
   use `pip install PyMySQL` and add this at the top of
   `jkuat_smartid/__init__.py`:
   ```python
   import pymysql; pymysql.install_as_MySQLdb()
   ```

## 3. Create the database in phpMyAdmin

1. Start XAMPP → **Start Apache + MySQL**
2. Open http://localhost/phpmyadmin
3. **New** → name **`jkuat_smartid`** → collation `utf8mb4_unicode_ci` → Create

Default XAMPP MySQL user is `root` with **empty** password — already configured
in `jkuat_smartid/settings.py`. Change there if yours differs.

## 4. Set up the project in VS Code

```bash
# Open the folder in VS Code
cd jkuat_smartid

# Create + activate a virtual env
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

VS Code will offer to use the venv interpreter — accept it
(bottom-right status bar → choose `./venv/...`).

## 5. Run migrations & create your first admin

```bash
python manage.py makemigrations accounts ids
python manage.py migrate

# Create the ICT Manager superuser
python manage.py createsuperuser
# username: ict_admin   email: ...   password: ...
```

Now open `http://127.0.0.1:8000/admin/` → edit your user → set **Role = ICT Manager**.

## 6. Start the dev server

```bash
python manage.py runserver
```

Visit:
- `http://127.0.0.1:8000/login/`     — login page (no role dropdown)
- `http://127.0.0.1:8000/register/`  — public student registration
- `http://127.0.0.1:8000/dashboard/` — landing after login
- `http://127.0.0.1:8000/my-id/`     — the user's own ID card + QR
- `http://127.0.0.1:8000/scanner/`   — live QR scanner (camera)
- `http://127.0.0.1:8000/students/`  — ICT only (CRUD)
- `http://127.0.0.1:8000/staff/`     — ICT only (CRUD)
- `http://127.0.0.1:8000/admin/`     — full Django admin

## 7. Create IDs & link them to users

1. In admin (or via `/students/new/` as ICT Manager) create a **User** with
   role *Student* — e.g. `jane.doe`.
2. Create a **StudentID** record linked to that user. Upload the photo.
   The QR code is generated automatically.
3. When the student logs in and goes to **My ID**, they see their card
   with the QR. The QR encodes `STUDENT:<uuid>`.
4. A Registrar / Hospital / Dean / ICT user opens **Scan QR**, scans the
   card, and the student's data + photo appear instantly. The scan is
   recorded in `ScanLog`.

Same flow for staff (no expiry shown).

## 8. Token Authentication (for mobile / external apps)

The project also exposes token endpoints:

| Method | URL                       | Body                          | Response                 |
|--------|---------------------------|-------------------------------|--------------------------|
| POST   | `/api/auth/register/`     | `{username,email,password,…}` | `{token, user}`          |
| POST   | `/api/auth/login/`        | `{username, password}`        | `{token, user}`          |
| GET    | `/api/auth/me/`           | —                             | current user             |
| GET    | `/api/students/`          | —                             | list (any auth user)     |
| POST   | `/api/students/`          | full payload                  | **ICT Manager only**     |
| POST   | `/api/scan/`              | `{payload, location}`         | resolved ID (scanners)   |

Add this header to every authenticated request:
```
Authorization: Token <the-token-from-login>
```

## 9. Security features included

- Custom `AUTH_USER_MODEL` with role enum — roles are **not** stored on profile
- DRF Token auth + Django session auth (both supported)
- Per-role DRF permission classes (`IsICTManager`, `CanScan`, `ReadOnlyOrICT`)
- CSRF protection on all HTML forms
- Password validators (min 8 chars, no common, no numeric-only)
- HttpOnly session cookies, X-Frame-Options DENY
- QR payload contains only a UUID — no PII leaks if a QR is photographed
- Every scan is audited in `ScanLog` (who/when/where/result)
- Public registration is locked to `STUDENT` role; staff/officials are
  provisioned only via admin (prevents privilege escalation)

## 10. Going to production

- Set `DEBUG = False`, `ALLOWED_HOSTS = ['your.domain']`
- Move `SECRET_KEY` to an environment variable
- Set `SECURE_SSL_REDIRECT = True`, `SESSION_COOKIE_SECURE = True`,
  `CSRF_COOKIE_SECURE = True`
- Run `python manage.py collectstatic`
- Serve via Gunicorn/uWSGI behind Nginx, MySQL on a hardened user
  (not `root`, no empty password)

---

### Project tree

```
jkuat_smartid/
├── manage.py
├── requirements.txt
├── jkuat_smartid/      # project settings
├── accounts/           # custom User + roles + token auth
├── ids/                # StudentID, StaffID, ScanLog, QR, scanner
├── templates/          # login, register, dashboard, ID card, scanner
├── static/
│   ├── css/app.css     # JKUAT green/gold design system
│   └── img/jkuat_logo.png
└── media/              # uploaded photos + generated QR codes
```

Happy building. — JKUAT Smart ID
