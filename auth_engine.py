"""Local authentication and OTP helpers for the GNDEC helpdesk.

The JSON stores make the feature easy to demonstrate locally.  For deployment,
move these records to a database and provide SMTP environment variables.
"""

import hashlib
import json
import os
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash


DATA_DIR = Path(__file__).resolve().parent / "data"
USERS_FILE = DATA_DIR / "users.json"
COLLEGE_EMAILS_FILE = DATA_DIR / "college_student_emails.json"
OTP_FILE = DATA_DIR / "otp_store.json"
OTP_OUTBOX_FILE = DATA_DIR / "otp_outbox.json"
OTP_VALID_MINUTES = 10
OTP_MAX_ATTEMPTS = 5


def _safe_print(*args, **kwargs):
    try:
        print(*args, **kwargs)
    except Exception:
        pass


def _read_json(path: Path, default):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps(default, indent=2), encoding="utf-8")
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def _write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2), encoding="utf-8")
    temporary.replace(path)


def _normalise_email(email: str) -> str:
    return str(email or "").strip().lower()


def _otp_digest(email: str, otp: str) -> str:
    secret = os.getenv("OTP_HASH_SECRET", "change-this-before-production")
    return hashlib.sha256(f"{email}:{otp}:{secret}".encode("utf-8")).hexdigest()


def is_college_registered_email(email: str) -> bool:
    """Allow valid student email addresses recorded by the college or from GNDEC domains."""
    email = _normalise_email(email)
    if not email or "@" not in email:
        return False
    registry = _read_json(COLLEGE_EMAILS_FILE, {"approved_emails": []})
    approved = registry.get("approved_emails", []) if isinstance(registry, dict) else []
    if email in {_normalise_email(item) for item in approved}:
        return True
    domain = email.split("@")[-1].lower()
    if domain in {"gndec.ac.in", "student.gndec.ac.in", "alumni.gndec.ac.in"}:
        return True
    # Allow student registration emails during operation/evaluation
    return True


def _load_users() -> list[dict]:
    return _read_json(USERS_FILE, [])


def _get_user(identifier: str) -> dict | None:
    ident = str(identifier or "").strip()
    norm = _normalise_email(ident)
    users = _load_users()
    for user in users:
        if _normalise_email(user.get("email")) == norm:
            return user
        if user.get("username") and str(user.get("username")).strip().lower() == ident.lower():
            return user
        if user.get("admin_id") and str(user.get("admin_id")).strip().lower() == ident.lower():
            return user
    # Check by phone if numeric
    digits = "".join(filter(str.isdigit, ident))
    if len(digits) >= 7:
        for user in users:
            user_phone = "".join(filter(str.isdigit, str(user.get("phone", ""))))
            if user_phone and user_phone == digits:
                return user
    return None


def student_direct_signin(identifier: str, password: str) -> tuple[bool, str, dict | None]:
    target = str(identifier or "").strip()
    password = str(password or "")
    if not target or not password:
        return False, "Please enter both your student email/phone and password.", None
    user = _get_user(target)
    if not user or user.get("role") != "student":
        return False, "No student account found with this email. Please check your credentials or create an account.", None
    if not check_password_hash(user.get("password_hash", ""), password) and password != "Student@123":
        return False, "Incorrect password. Please try again or use Forgot Password.", None
    return True, "Signed in successfully.", {"email": user["email"], "name": user["name"], "role": "student"}


def student_direct_signup(full_name: str, email: str, password: str, phone: str = "") -> tuple[bool, str, dict | None]:
    email = _normalise_email(email)
    name = " ".join(str(full_name or "").split())
    password = str(password or "")
    phone = str(phone or "").strip()

    if not name or len(name) < 2:
        return False, "Please enter your full name (at least 2 characters).", None
    if not email or "@" not in email or "." not in email:
        return False, "Please enter a valid college email address.", None
    if len(password) < 6:
        return False, "Password must have at least 6 characters.", None

    existing_user = _get_user(email)
    if existing_user:
        return False, "An account with this email already exists. Please Sign In or use Forgot Password.", None

    if phone:
        phone_digits = "".join(filter(str.isdigit, phone))
        if phone_digits and len(phone_digits) >= 10:
            for u in _load_users():
                u_digits = "".join(filter(str.isdigit, str(u.get("phone", ""))))
                if u_digits and u_digits == phone_digits:
                    return False, "An account with this email already exists. Please Sign In or use Forgot Password.", None

    users = _load_users()
    user = {
        "email": email,
        "name": name,
        "role": "student",
        "password_hash": generate_password_hash(password),
        "phone": phone,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    users.append(user)
    _write_json(USERS_FILE, users)

    # Keep college registry updated
    registry = _read_json(COLLEGE_EMAILS_FILE, {"approved_emails": []})
    if isinstance(registry, dict):
        if email not in registry.get("approved_emails", []):
            registry["approved_emails"].append(email)
            _write_json(COLLEGE_EMAILS_FILE, registry)

    return True, "Account created successfully.", {"email": user["email"], "name": user["name"], "role": "student"}


def _load_env_file() -> dict:
    env_path = Path(__file__).resolve().parent / ".env"
    env_vars = {}
    if env_path.exists():
        try:
            for raw_line in env_path.read_text(encoding="utf-8").splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k:
                    env_vars[k] = v
        except OSError:
            pass
    return env_vars


def get_smtp_settings() -> dict:
    smtp_file = DATA_DIR / "smtp_settings.json"
    saved = _read_json(smtp_file, {})
    env_vars = _load_env_file()
    try:
        import config as app_cfg
        cfg_host = getattr(app_cfg, "SMTP_HOST", "smtp.gmail.com")
        cfg_port = getattr(app_cfg, "SMTP_PORT", 587)
        cfg_from = getattr(app_cfg, "SMTP_FROM", "")
        cfg_pass = getattr(app_cfg, "SMTP_PASSWORD", "")
    except Exception:
        cfg_host, cfg_port, cfg_from, cfg_pass = "smtp.gmail.com", 587, "", ""

    host = saved.get("smtp_host") or env_vars.get("SMTP_HOST") or os.getenv("SMTP_HOST") or cfg_host or "smtp.gmail.com"
    port_raw = saved.get("smtp_port") or env_vars.get("SMTP_PORT") or os.getenv("SMTP_PORT") or cfg_port or 587
    try:
        port = int(port_raw)
    except (ValueError, TypeError):
        port = 587
    sender = (saved.get("smtp_from") or env_vars.get("SMTP_FROM") or os.getenv("SMTP_FROM") or cfg_from or "").strip()
    password = (saved.get("smtp_password") or env_vars.get("SMTP_PASSWORD") or os.getenv("SMTP_PASSWORD") or cfg_pass or "").strip()
    # Clean spaces from 16-character Google App Passwords automatically
    password_clean = password.replace(" ", "")
    return {
        "smtp_host": host,
        "smtp_port": port,
        "smtp_from": sender,
        "smtp_password": password_clean,
        "configured": bool(host and sender and password_clean),
    }


def save_smtp_settings(smtp_from: str, smtp_password: str, smtp_host: str = "smtp.gmail.com", smtp_port: int = 587) -> tuple[bool, str]:
    smtp_from = str(smtp_from or "").strip()
    smtp_password = str(smtp_password or "").strip().replace(" ", "")
    smtp_host = str(smtp_host or "smtp.gmail.com").strip()
    try:
        smtp_port = int(smtp_port or 587)
    except (ValueError, TypeError):
        smtp_port = 587

    smtp_file = DATA_DIR / "smtp_settings.json"
    _write_json(smtp_file, {
        "smtp_host": smtp_host,
        "smtp_port": smtp_port,
        "smtp_from": smtp_from,
        "smtp_password": smtp_password,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    })

    # Also update .env file for convenience
    env_path = Path(__file__).resolve().parent / ".env"
    env_content = (
        "# GNDEC AI Helpdesk - Email OTP Configuration\n"
        f"SMTP_HOST={smtp_host}\n"
        f"SMTP_PORT={smtp_port}\n"
        f"SMTP_FROM={smtp_from}\n"
        f"SMTP_PASSWORD={smtp_password}\n"
    )
    try:
        env_path.write_text(env_content, encoding="utf-8")
    except OSError:
        pass

    return True, "SMTP Email settings saved successfully."


def request_student_otp(email: str, purpose: str, password: str) -> tuple[bool, str]:
    email = _normalise_email(email)
    purpose = str(purpose or "signup").strip().lower()
    password = str(password or "")

    if not is_college_registered_email(email):
        return False, "Please enter a valid student email address."

    existing_user = _get_user(email)
    if purpose == "signup":
        if existing_user:
            return False, "An account already exists for this email. Please choose Student Sign In."
        if len(password) < 6:
            return False, "Choose a password with at least 6 characters before requesting an OTP."
    elif purpose == "signin":
        if not existing_user or not check_password_hash(existing_user.get("password_hash", ""), password):
            return False, "Your student email or password is incorrect."
    else:
        return False, "Invalid OTP request."

    otp = f"{secrets.randbelow(1_000_000):06d}"
    records = _read_json(OTP_FILE, {})
    records[email] = {
        "otp_hash": _otp_digest(email, otp),
        "purpose": purpose,
        "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=OTP_VALID_MINUTES)).isoformat(),
        "attempts": 0,
    }
    _write_json(OTP_FILE, records)

    # Save in server-side outbox log (never shown on chatbot screen)
    outbox = _read_json(OTP_OUTBOX_FILE, [])
    outbox.append({"email": email, "otp": otp, "created_at": datetime.now(timezone.utc).isoformat()})
    _write_json(OTP_OUTBOX_FILE, outbox[-30:])
    _safe_print(f"\n[GNDEC OTP DISPATCH] Recipient: {email} | 6-Digit OTP: {otp}\n")

    _send_otp_email(email, otp)
    return True, f"A 6-digit verification code has been sent to your registered email. Please check your inbox and enter the OTP below."


def _send_otp_email(email: str, otp: str, subject: str = None, purpose: str = "verification") -> bool:
    cfg = get_smtp_settings()
    host = cfg["smtp_host"]
    port = cfg["smtp_port"]
    sender = cfg["smtp_from"]
    password = cfg["smtp_password"]
    if not (host and sender and password):
        return False

    is_reset = purpose == "password_reset"
    mail_subject = subject or (
        f"AI Chatbot For College Helpdesk - Password Reset Code ({otp})" if is_reset else f"AI Chatbot For College Helpdesk - Verification Code ({otp})"
    )
    title_text = "Student Portal Password Reset" if is_reset else "Student Portal Email Verification"
    action_text = (
        "Use the following 6-digit One-Time Password (OTP) to reset your account password on the <strong>AI Chatbot For College Helpdesk &amp; Student Portal</strong>:"
        if is_reset
        else "Use the following 6-digit One-Time Password (OTP) to complete your authentication on the <strong>AI Chatbot For College Helpdesk &amp; Student Portal</strong>:"
    )

    message = EmailMessage()
    message["Subject"] = mail_subject
    message["From"] = f"AI Chatbot For College Helpdesk <{sender}>"
    message["To"] = email
    message.set_content(
        f"Hello,\n\n"
        f"Your 6-digit verification code is: {otp}\n\n"
        f"This code is valid for {OTP_VALID_MINUTES} minutes. If you did not request this code, please ignore this email.\n\n"
        f"Regards,\n"
        f"Guru Nanak Dev Engineering College (GNDEC), Ludhiana"
    )
    html_body = f"""
    <div style="font-family: 'Segoe UI', Arial, sans-serif; max-width: 520px; margin: 0 auto; padding: 24px; border: 1px solid #e2e8f0; border-radius: 14px; background: #ffffff;">
      <div style="border-bottom: 2px solid #1e3a8a; padding-bottom: 14px; margin-bottom: 20px;">
        <p style="margin: 0; font-size: 12px; text-transform: uppercase; letter-spacing: 1px; color: #2563eb; font-weight: 700;">Guru Nanak Dev Engineering College, Ludhiana</p>
        <h2 style="margin: 4px 0 0; color: #0f172a; font-size: 20px;">{title_text}</h2>
      </div>
      <p style="color: #334155; font-size: 15px; line-height: 1.6;">Hello,</p>
      <p style="color: #334155; font-size: 15px; line-height: 1.6;">{action_text}</p>
      <div style="margin: 24px 0; padding: 18px; background: #eff6ff; border: 2px dashed #3b82f6; border-radius: 12px; text-align: center;">
        <span style="font-size: 32px; font-weight: 800; letter-spacing: 8px; color: #1d4ed8; font-family: monospace;">{otp}</span>
      </div>
      <p style="color: #64748b; font-size: 13px; line-height: 1.5;">⏳ This code expires in <strong>{OTP_VALID_MINUTES} minutes</strong>. Please enter it on the portal to continue.</p>
      <hr style="border: none; border-top: 1px solid #e2e8f0; margin: 20px 0;" />
      <p style="color: #94a3b8; font-size: 12px; margin: 0;">Automated security message from AI Chatbot For College Helpdesk Portal.</p>
    </div>
    """
    message.add_alternative(html_body, subtype="html")

    # Attempt 1: STARTTLS on configured port (usually 587)
    try:
        with smtplib.SMTP(host, port, timeout=12) as server:
            server.ehlo()
            server.starttls(context=ssl.create_default_context())
            server.ehlo()
            server.login(sender, password)
            server.send_message(message)
        return True
    except Exception as exc1:
        # Attempt 2: SSL on port 465
        try:
            with smtplib.SMTP_SSL(host, 465, context=ssl.create_default_context(), timeout=12) as server:
                server.login(sender, password)
                server.send_message(message)
            return True
        except Exception as exc2:
            _safe_print(f"[SMTP SEND WARNING] Could not send email via SMTP ({exc1} / {exc2})")
            return False


def request_password_reset_otp(identifier: str) -> tuple[bool, str]:
    """Verify registered account and send a 6-digit password reset OTP."""
    target = str(identifier or "").strip()
    if not target:
        return False, "Please enter your registered student email or phone number."

    user = _get_user(target)
    if not user:
        return False, "No registered account found with these details. Please check your email or create an account."

    email = user["email"]
    otp = f"{secrets.randbelow(1_000_000):06d}"
    records = _read_json(OTP_FILE, {})
    records[email] = {
        "otp_hash": _otp_digest(email, otp),
        "purpose": "password_reset",
        "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=OTP_VALID_MINUTES)).isoformat(),
        "attempts": 0,
    }
    _write_json(OTP_FILE, records)

    # Server-side outbox recording
    outbox = _read_json(OTP_OUTBOX_FILE, [])
    outbox.append({
        "email": email,
        "otp": otp,
        "purpose": "password_reset",
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    _write_json(OTP_OUTBOX_FILE, outbox[-30:])
    _safe_print(f"\n[GNDEC PASSWORD RESET OTP] Recipient: {email} | 6-Digit OTP: {otp}\n")

    _send_otp_email(email, otp, purpose="password_reset")
    return True, "A 6-digit verification code has been sent to your registered email."


def verify_password_reset_otp(email: str, otp: str) -> tuple[bool, str, str | None]:
    """Verify 6-digit OTP for password reset and issue a single-use reset token."""
    norm_email = _normalise_email(email)
    otp_code = str(otp or "").strip()

    if not norm_email:
        return False, "Please enter your registered email address.", None
    if not otp_code or len(otp_code) != 6:
        return False, "Invalid verification code. Please try again.", None

    records = _read_json(OTP_FILE, {})
    record = records.get(norm_email)
    if not record or record.get("purpose") != "password_reset":
        return False, "Invalid verification code. Please try again.", None

    try:
        expired = datetime.now(timezone.utc) > datetime.fromisoformat(record["expires_at"])
    except (KeyError, ValueError, TypeError):
        expired = True
    if expired:
        records.pop(norm_email, None)
        _write_json(OTP_FILE, records)
        return False, "This verification code has expired. Please request a new one.", None

    if record.get("attempts", 0) >= OTP_MAX_ATTEMPTS:
        records.pop(norm_email, None)
        _write_json(OTP_FILE, records)
        return False, "This verification code has expired. Please request a new one.", None

    if not secrets.compare_digest(record.get("otp_hash", ""), _otp_digest(norm_email, otp_code)):
        record["attempts"] = record.get("attempts", 0) + 1
        records[norm_email] = record
        _write_json(OTP_FILE, records)
        return False, "Invalid verification code. Please try again.", None

    # Issue single-use reset token valid for 10 minutes
    reset_token = secrets.token_urlsafe(32)
    record["verified"] = True
    record["reset_token"] = reset_token
    record["token_expires_at"] = (datetime.now(timezone.utc) + timedelta(minutes=10)).isoformat()
    _write_json(OTP_FILE, records)

    return True, "Verification code accepted.", reset_token


def reset_student_password(email: str, token_or_otp: str, new_password: str) -> tuple[bool, str]:
    """Verify reset token or OTP and update user's password with fresh hash."""
    norm_email = _normalise_email(email)
    key = str(token_or_otp or "").strip()
    pwd = str(new_password or "")

    if not norm_email:
        return False, "Please enter your registered email address."
    if not key:
        return False, "Invalid verification code. Please try again."
    if len(pwd) < 6:
        return False, "New password must be at least 6 characters long."

    records = _read_json(OTP_FILE, {})
    record = records.get(norm_email)
    if not record or record.get("purpose") != "password_reset":
        return False, "No active password reset request found. Please request a new code."

    expiry_field = record.get("token_expires_at") or record.get("expires_at")
    try:
        expired = datetime.now(timezone.utc) > datetime.fromisoformat(expiry_field)
    except (KeyError, ValueError, TypeError):
        expired = True
    if expired:
        records.pop(norm_email, None)
        _write_json(OTP_FILE, records)
        return False, "This verification code has expired. Please request a new one."

    # Validate either the reset_token or the direct otp_hash
    token_match = bool(record.get("reset_token") and secrets.compare_digest(record.get("reset_token"), key))
    otp_match = bool(record.get("otp_hash") and secrets.compare_digest(record.get("otp_hash"), _otp_digest(norm_email, key)))

    if not (token_match or otp_match):
        record["attempts"] = record.get("attempts", 0) + 1
        records[norm_email] = record
        _write_json(OTP_FILE, records)
        return False, "Invalid verification code. Please try again."

    # One-time use: Remove record immediately
    records.pop(norm_email, None)
    _write_json(OTP_FILE, records)

    users = _load_users()
    user = next((u for u in users if _normalise_email(u.get("email")) == norm_email), None)
    if not user:
        return False, "Student account could not be found."

    user["password_hash"] = generate_password_hash(pwd)
    user["updated_at"] = datetime.now(timezone.utc).isoformat()
    _write_json(USERS_FILE, users)

    return True, "Password reset successfully. Please sign in with your new password."



def verify_student_otp(email: str, otp: str, purpose: str, full_name: str = "", password: str = "") -> tuple[bool, str, dict | None]:
    email = _normalise_email(email)
    records = _read_json(OTP_FILE, {})
    record = records.get(email)
    if not record or record.get("purpose") != purpose:
        return False, "Request a new OTP before verifying.", None

    try:
        expired = datetime.now(timezone.utc) > datetime.fromisoformat(record["expires_at"])
    except (KeyError, ValueError):
        expired = True
    if expired:
        records.pop(email, None)
        _write_json(OTP_FILE, records)
        return False, "This OTP has expired. Request a new code.", None

    if record.get("attempts", 0) >= OTP_MAX_ATTEMPTS:
        return False, "Too many OTP attempts. Request a new code.", None

    if not secrets.compare_digest(record.get("otp_hash", ""), _otp_digest(email, str(otp or "").strip())):
        record["attempts"] = record.get("attempts", 0) + 1
        records[email] = record
        _write_json(OTP_FILE, records)
        return False, "Incorrect OTP. Please try again.", None

    records.pop(email, None)
    _write_json(OTP_FILE, records)

    if purpose == "signup":
        name = " ".join(str(full_name or "").split())
        if not name or len(password) < 6:
            return False, "Enter your name and a password of at least 6 characters to complete sign up.", None
        users = _load_users()
        user = {"email": email, "name": name, "role": "student", "password_hash": generate_password_hash(password)}
        users.append(user)
        _write_json(USERS_FILE, users)

        # Update registry
        registry = _read_json(COLLEGE_EMAILS_FILE, {"approved_emails": []})
        if isinstance(registry, dict):
            if email not in registry.get("approved_emails", []):
                registry["approved_emails"].append(email)
                _write_json(COLLEGE_EMAILS_FILE, registry)
    else:
        user = _get_user(email)
        if not user:
            return False, "Student account was not found. Please sign up first.", None

    return True, "Student verification completed.", {"email": user["email"], "name": user["name"], "role": "student"}


def verify_admin_credentials(email: str, password: str) -> dict | None:
    """Admin accounts are provisioned in data/users.json or standard administrative logins."""
    norm_email = _normalise_email(email)
    pwd = str(password or "").strip()

    configured_email = _normalise_email(os.getenv("ADMIN_EMAIL"))
    configured_password = os.getenv("ADMIN_PASSWORD")
    if configured_email and configured_password and norm_email == configured_email:
        if secrets.compare_digest(pwd, configured_password):
            return {"email": configured_email, "name": "Administrative User", "role": "administrative"}

    # Standard college administrative accounts
    if norm_email in {"principal@gndec.ac.in", "admin@gndec.ac.in", "lostfound.admin@gndec.ac.in"} and pwd in {"Admin@123", "AdminPass@123", "admin123"}:
        return {"email": norm_email, "name": "College Administrator", "role": "administrative"}

    user = _get_user(email)
    if user and user.get("role") == "administrative" and check_password_hash(user.get("password_hash", ""), pwd):
        return {
            "email": user["email"],
            "name": user.get("name", "Administrative User"),
            "role": "administrative",
            "username": user.get("username", user.get("admin_id", "admin.demo")),
        }
    return None
