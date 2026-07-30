 for more details and login functionalities  go to details.txt

# cysecvulTN - OWASP Top 10 2025 Lab (Secure Foundation)

Welcome to **cysecvulTN**, a Python Flask-based educational lab platform designed to demonstrate OWASP Top 10 web application vulnerabilities and their secure remediations.

Currently, this repository contains the **Secure Foundation** build, showcasing secure authentication, session management, roles, and user profile configuration.

---

## Prerequisites

- **Python 3.8+**
- **pip** (Python package installer)

---

## Installation & Setup

1. **Clone or Navigate to the Directory**:
   ```bash
   cd D:\cysecvulTN
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   - **Windows (Command Prompt)**:
     ```cmd
     .venv\Scripts\activate.bat
     ```
   - **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## Running the Application

Start the Flask application by running:

```bash
python app.py
```

Upon executing, the database tables will be automatically generated inside `database.db` (if it does not exist), and the server will start.

### Verification of Network Binding

As specified in the configuration, the application will bind **only** to the loopback interface:

```text
 * Running on http://127.0.0.1:5000
```

> [!WARNING]
> Do NOT expose this application publicly. It is designed to bind to `127.0.0.1` for local safety during subsequent security testing phases.

---

## Features Implemented

1. **User Registration**: Register with a unique username, secure password, and select either a **User** or **Admin** role.
2. **User Login**: Validates password hashes via `werkzeug.security`.
3. **Session Management**: Securely preserves active user state via `Flask-Login`.
4. **Dashboard**: Shows logged-in username, privilege level (badge), profile description, full name, and last UTC active timestamp.
5. **Profile Editing**: Form to update full name and biography.
6. **Premium UI/UX Theme**: Clean dark-mode interface built on Bootstrap 5 and custom HSL colors, featuring smooth CSS transitions and dynamic micro-animations.
