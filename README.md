# GNDEC Chatbot Fresh Project

A clean Flask GNDEC helper chatbot with:
- dark modern UI
- multilingual selector
- direct official URL/PDF opening
- timetable link resolution from official department timetable pages where possible
- academic calendar PDF, fee notice PDF, hostel PDFs, library and admission official links

## Project Objectives
- Help students and visitors quickly access official GNDEC information.
- Provide multilingual support across English, Hindi, Punjabi, Hinglish, and Roman Punjabi.
- Provide three role-based modules: Guest, Student, and Administrative.
- Allow only students whose email was supplied to GNDEC at admission to create an account or sign in. Every student sign-up and sign-in requires email OTP verification.
- Allow verified students to interact with administrators and request document approval digitally through chatbot-guided workflows and official support links.

## Access modules

- **Guest module:** Public chatbot and official GNDEC information.
- **Student module:** College-email restricted account, password plus OTP verification, and private document-request history.
- **Administrative module:** Sign-in-only dashboard for reviewing and updating all student requests. Administrative accounts are never publicly created.

### Local demo configuration

1. Add the admission-time email addresses that the college has approved to `data/college_student_emails.json`. A non-real demonstration address is already present.
2. For local testing without an email server, generated OTPs are written to `data/otp_outbox.json`. The code is never returned by the API or shown in the UI.
3. Before deployment, set `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, `SMTP_PASSWORD`, `FLASK_SECRET_KEY`, and `OTP_HASH_SECRET` as environment variables. Do not deploy with the local OTP outbox.
4. Provision an administrator using either `ADMIN_EMAIL` and `ADMIN_PASSWORD` environment variables or a password-hashed `administrative` entry in `data/users.json`.

## Planning Assets
- `data/gndec_chatbot_blueprint.md`: intent roadmap, source map, personas, and build priorities
- `data/gndec_intent_dataset.json`: categorized seed intent dataset with sample queries and official source mapping

## Run
py -m venv venv
venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py

Open http://127.0.0.1:5000
