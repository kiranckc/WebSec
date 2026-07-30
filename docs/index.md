# cysecvulTN - OWASP Top 10 2025 Lab Documentation

Welcome to the documentation for **cysecvulTN**.

This project is a localized educational playground designed to demonstrate and verify the implementation of OWASP Top 10 vulnerabilities (slated for subsequent iterations).

## Architecture

The project is designed using the Python Flask micro-framework and follows modern web architectural design:

```
cysecvulTN/
│
├── app.py              # Application entry point (Factory Pattern)
├── config.py           # Configuration parameters (Environment variables, SQLite)
├── requirements.txt    # Application dependencies
├── database.db         # SQLite relational database (created on first run)
│
├── models/             # SQLAlchemy Database Models
│   ├── __init__.py     # Exposes DB session & models
│   ├── user.py         # User model containing authentication & roles
│   └── profile.py      # Profile model detailing extra user attributes
│
├── routes/             # Controller Blueprints
│   ├── __init__.py     # Exposes blueprint loaders
│   ├── auth.py         # Handles registration, login, session validation
│   └── main.py         # Handles main routes (home, dashboard, profile update)
│
├── templates/          # HTML Templates (Jinja2)
│   ├── base.html       # Parent shell template with glass navbar
│   ├── home.html       # Dynamic splash page
│   ├── register.html   # User signup
│   ├── login.html      # User login
│   ├── dashboard.html  # Secure interactive dashboard
│   └── profile.html    # Profile custom editing
│
└── static/             # Static Assets
    ├── css/
    │   └── style.css   # Cyber-security premium theme custom style variables
    └── js/
        └── main.js     # Form controls and validation scripting
```

## Security Features in Foundation

- **Password Hashing**: Stored using PBKDF2 with SHA256 through `werkzeug.security`.
- **Session Management**: Handled via `Flask-Login` cookies with standard session expiration and flags.
- **Relational Integrity**: Enforced through SQL constraints using SQLAlchemy (1-to-1 relationship User and Profile, cascading deletes).
- **Network Isolation**: Binds explicitly to localhost `127.0.0.1`.
