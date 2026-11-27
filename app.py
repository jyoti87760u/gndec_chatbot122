import json
import os
import sys
from functools import wraps

if sys.stdout:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if sys.stderr:
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from datetime import timedelta
from flask import Flask, render_template, request, jsonify, redirect, session, url_for, Response, stream_with_context
from flask_cors import CORS
from auth_engine import (
    get_smtp_settings,
    request_password_reset_otp,
    request_student_otp,
    reset_student_password,
    save_smtp_settings,
    student_direct_signin,
    student_direct_signup,
    verify_admin_credentials,
    verify_password_reset_otp,
    verify_student_otp,
)
from chatbot.lost_found_engine import (
    CATEGORIES as LF_CATEGORIES,
    VALID_STATUSES as LF_VALID_STATUSES,
    create_report,
    get_all_reports_admin,
    get_settings as get_lf_settings,
    get_student_notifications,
    get_student_report_by_id,
    get_student_reports,
    mark_notification_read,
    update_report_status_admin,
    update_settings as update_lf_settings,
    verify_match_admin,
)
from chatbot.parser import parse_query
from chatbot.request_engine import (
    admin_update_request,
    build_request_response,
    get_admin_requests,
    get_request_history,
    update_request_status,
)
from chatbot.response_engine import generate_response, generate_response_stream
from chatbot.speech_engine import clean_text_for_speech, detect_speech_lang, generate_speech_audio, transcribe_audio_bytes
from chatbot.academic_mentor_engine import (
    add_or_update_semester_record,
    chat_academic_mentor,
    confirm_and_save_marksheet,
    delete_semester_record,
    delete_student_document,
    extract_academic_data_from_file,
    generate_performance_analysis,
    get_academic_chat_response,
    get_student_folders_data,
    get_student_profile,
    save_student_profile,
    save_uploaded_document,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "replace-this-secret-before-production")
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(days=7)
CORS(app)



@app.after_request
def add_cache_headers(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


def current_user():
    return session.get("user", {"role": "guest", "name": "Guest"})


def require_role(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            user = current_user()
            if user.get("role") not in roles:
                return jsonify({"message": "Please sign in with the required account to access this feature."}), 403
            return view(*args, **kwargs)
        return wrapped
    return decorator


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/admin-panel")
def admin_panel():
    if current_user().get("role") != "administrative":
        return redirect(url_for("home"))
    return render_template("admin_panel.html")


@app.route("/auth/session", methods=["GET"])
def auth_session():
    return jsonify({"user": current_user()})


@app.route("/auth/guest", methods=["POST"])
def continue_as_guest():
    session.pop("user", None)
    return jsonify({"message": "Guest module is active.", "user": current_user()})


@app.route("/auth/student/sign-in", methods=["POST"])
def student_sign_in():
    payload = request.get_json(force=True) or {}
    identifier = payload.get("email") or payload.get("identifier")
    success, message, user = student_direct_signin(identifier, payload.get("password"))
    if not success:
        return jsonify({"message": message}), 400
    session["user"] = user
    session.permanent = True
    return jsonify({"message": message, "user": user}), 200


@app.route("/auth/student/sign-up", methods=["POST"])
def student_sign_up():
    payload = request.get_json(force=True) or {}
    success, message, user = student_direct_signup(
        payload.get("full_name"),
        payload.get("email"),
        payload.get("password"),
        phone=payload.get("phone", ""),
    )
    if not success:
        return jsonify({"message": message}), 400
    session["user"] = user
    session.permanent = True
    return jsonify({"message": message, "user": user}), 201


@app.route("/auth/student/forgot-password", methods=["POST"])
def student_forgot_password():
    payload = request.get_json(force=True) or {}
    identifier = payload.get("email") or payload.get("identifier")
    success, message = request_password_reset_otp(identifier)
    return jsonify({"message": message, "success": success}), (200 if success else 400)


@app.route("/auth/student/verify-reset-otp", methods=["POST"])
def student_verify_reset_otp():
    payload = request.get_json(force=True) or {}
    email = payload.get("email")
    otp = payload.get("otp")
    success, message, reset_token = verify_password_reset_otp(email, otp)
    if not success:
        return jsonify({"message": message, "success": False}), 400
    return jsonify({"message": message, "success": True, "reset_token": reset_token}), 200


@app.route("/auth/student/reset-password", methods=["POST"])
def student_reset_password():
    payload = request.get_json(force=True) or {}
    email = payload.get("email")
    token_or_otp = payload.get("reset_token") or payload.get("otp")
    new_password = payload.get("new_password")
    success, message = reset_student_password(email, token_or_otp, new_password)
    return jsonify({"message": message, "success": success}), (200 if success else 400)


@app.route("/auth/student/request-otp", methods=["POST"])
def student_request_otp():
    payload = request.get_json(force=True) or {}
    success, message = request_student_otp(payload.get("email"), payload.get("purpose"), payload.get("password"))
    return jsonify({"message": message, "email_sent": success}), (200 if success else 400)


@app.route("/api/admin/smtp-settings", methods=["GET", "POST"])
def admin_smtp_settings():
    if current_user().get("role") != "administrative":
        return jsonify({"message": "Administrative access required."}), 403
    if request.method == "POST":
        payload = request.get_json(force=True) or {}
        success, message = save_smtp_settings(
            smtp_from=payload.get("smtp_from"),
            smtp_password=payload.get("smtp_password"),
            smtp_host=payload.get("smtp_host", "smtp.gmail.com"),
            smtp_port=payload.get("smtp_port", 587),
        )
        return jsonify({"message": message, "settings": get_smtp_settings()}), (200 if success else 400)
    cfg = get_smtp_settings()
    display_cfg = dict(cfg)
    if display_cfg.get("smtp_password"):
        display_cfg["smtp_password_masked"] = "•" * 8
    return jsonify({"settings": display_cfg})


@app.route("/api/admin/test-smtp", methods=["POST"])
def admin_test_smtp():
    if current_user().get("role") != "administrative":
        return jsonify({"message": "Administrative access required."}), 403
    payload = request.get_json(force=True) or {}
    recipient = payload.get("test_email") or current_user().get("email") or "principal@gndec.ac.in"
    from auth_engine import _send_otp_email
    sent = _send_otp_email(recipient, "987654")
    if sent:
        return jsonify({"message": f"Test email sent successfully to {recipient}!"}), 200
    return jsonify({"message": "Failed to send test email. Please verify your Gmail address and 16-character Google App Password."}), 400



@app.route("/auth/student/verify-otp", methods=["POST"])
def student_verify_otp():
    payload = request.get_json(force=True) or {}
    success, message, user = verify_student_otp(
        payload.get("email"),
        payload.get("otp"),
        payload.get("purpose"),
        payload.get("full_name"),
        payload.get("password"),
    )
    if not success:
        return jsonify({"message": message}), 400
    session["user"] = user
    session.permanent = True
    return jsonify({"message": message, "user": user})



@app.route("/auth/admin/sign-in", methods=["POST"])
def admin_sign_in():
    payload = request.get_json(force=True) or {}
    user = verify_admin_credentials(payload.get("email"), payload.get("password"))
    if not user:
        return jsonify({"message": "Administrative email or password is incorrect."}), 401
    session["user"] = user
    return jsonify({"message": "Administrative module is active.", "user": user})


@app.route("/auth/sign-out", methods=["POST"])
def sign_out():
    session.pop("user", None)
    return jsonify({"message": "You have signed out.", "user": current_user()})


@app.route("/chat", methods=["POST"])
def chat():
    try:
        payload = request.get_json(force=True)
        message = (payload.get("message") or "").strip()
        language = payload.get("language", "auto")

        if not message:
            return jsonify({
                "reply": "Please type a message.",
                "type": "text",
                "meta": None
            }), 400

        history = payload.get("history")
        if history is None:
            history = session.get("chat_history", [])

        print("USER MESSAGE:", message)
        print("LANGUAGE:", language)

        parsed = parse_query(message, language, history=history)
        parsed["user"] = current_user()

        result = generate_response(parsed)

        # Maintain session chat history
        session_history = session.get("chat_history", [])
        session_history.append({"role": "user", "text": message})
        session_history.append({"role": "assistant", "text": result.get("reply", "") if isinstance(result, dict) else ""})
        session["chat_history"] = session_history[-10:]

        if not isinstance(result, dict):
            result = {
                "reply": "Sorry, I could not process your request.",
                "type": "text",
                "meta": None
            }

        if "type" not in result:
            result["type"] = "text"

        if "meta" not in result:
            result["meta"] = None

        parsed_lang = (parsed or {}).get("response_language") or (parsed or {}).get("language") or language
        if "speech_lang" not in result:
            result["speech_lang"] = detect_speech_lang(result.get("reply", ""), hint_lang=parsed_lang)

        if "speech_text" not in result:
            result["speech_text"] = clean_text_for_speech(result.get("reply", ""))

        return jsonify(result)

    except Exception as e:
        print(f"Server Error: {e}")
        return jsonify({
            "reply": "Internal Server Error occurred.",
            "type": "text",
            "meta": None,
            "speech_text": "An internal server error occurred.",
            "speech_lang": "en"
        }), 500


@app.route("/chat/stream", methods=["POST"])
def chat_stream():
    try:
        payload = request.get_json(force=True) or {}
        message = (payload.get("message") or "").strip()
        language = payload.get("language", "auto")
        history = payload.get("history")
        if history is None:
            history = session.get("chat_history", [])

        if not message:
            def err_gen():
                yield f"data: {json.dumps({'type': 'error', 'reply': 'Please type a message.'})}\n\n"
            return Response(err_gen(), mimetype="text/event-stream")

        print("STREAM USER MESSAGE:", message)
        print("STREAM LANGUAGE:", language)

        parsed = parse_query(message, language, history=history)
        parsed["user"] = current_user()

        def event_stream():
            full_reply = []
            try:
                for event in generate_response_stream(parsed):
                    if event.get("type") == "done":
                        full_reply.append(event.get("full_text", ""))
                    yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
            except Exception as ex:
                print("Event stream error:", ex)
                yield f"data: {json.dumps({'type': 'error', 'reply': str(ex)})}\n\n"

        return Response(
            stream_with_context(event_stream()),
            mimetype="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
                "Connection": "keep-alive"
            }
        )
    except Exception as e:
        print(f"Chat Stream Route Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/tts", methods=["GET", "POST"])
def get_tts():
    try:
        if request.method == "POST":
            payload = request.get_json(force=True) or {}
            text = payload.get("text", "")
            lang = payload.get("lang", "auto")
        else:
            text = request.args.get("text", "")
            lang = request.args.get("lang", "auto")

        text = (text or "").strip()
        if not text:
            return jsonify({"error": "No text provided"}), 400

        audio_bytes, mime_type = generate_speech_audio(text, lang=lang)
        if not audio_bytes:
            return jsonify({"error": mime_type or "Failed to generate speech"}), 500

        return Response(
            audio_bytes,
            mimetype=mime_type,
            headers={
                "Cache-Control": "public, max-age=86400",
                "Accept-Ranges": "bytes"
            }
        )
    except Exception as e:
        print(f"TTS API Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/api/speech/transcribe", methods=["POST"])
def transcribe_speech():
    """
    Multilingual speech recognition endpoint supporting Punjabi (Gurmukhi & Roman/Pinglish),
    Hindi (Devanagari & Roman/Hinglish), and English.
    Accepts multipart audio file or raw bytes / base64 payload.
    """
    try:
        audio_bytes = None
        mime_type = "audio/webm"
        hint_lang = "auto"

        if "audio" in request.files:
            file_obj = request.files["audio"]
            audio_bytes = file_obj.read()
            mime_type = file_obj.mimetype or "audio/webm"
            hint_lang = request.form.get("lang") or request.form.get("language") or "auto"
        elif request.is_json:
            payload = request.get_json(force=True) or {}
            raw_b64 = payload.get("audio_base64", "")
            if raw_b64:
                import base64
                if "," in raw_b64:
                    raw_b64 = raw_b64.split(",", 1)[1]
                audio_bytes = base64.b64decode(raw_b64)
            mime_type = payload.get("mime_type", "audio/webm")
            hint_lang = payload.get("lang") or payload.get("language") or "auto"
        else:
            audio_bytes = request.get_data()
            mime_type = request.content_type or "audio/webm"
            hint_lang = request.args.get("lang", "auto")

        if not audio_bytes:
            return jsonify({"transcript": "", "error": "No audio received", "success": False}), 400

        transcript, detected_lang, confidence = transcribe_audio_bytes(
            audio_bytes=audio_bytes,
            mime_type=mime_type,
            hint_lang=hint_lang
        )

        return jsonify({
            "transcript": transcript,
            "detected_language": detected_lang,
            "confidence": confidence,
            "success": bool(transcript)
        }), 200

    except Exception as e:
        print(f"Speech transcribe endpoint error: {e}")
        return jsonify({"transcript": "", "error": str(e), "success": False}), 500


@app.route("/api/crawler/documents", methods=["GET"])
def get_crawler_documents():
    try:
        from scraper.crawler import get_indexed_documents
        docs = get_indexed_documents()
        return jsonify({"total": len(docs), "documents": docs[:50]})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/request-support", methods=["POST"])
@require_role("student")
def request_support():
    try:
        payload = request.get_json(force=True) or {}
        user = current_user()
        payload["student_name"] = payload.get("student_name") or user.get("name", "")
        result = build_request_response(payload, owner_email=user.get("email", ""))
        return jsonify(result)
    except Exception as e:
        print(f"Request Support Error: {e}")
        return jsonify({
            "reply": "Request section could not process the submission.",
            "type": "request",
            "meta": None
        }), 500


@app.route("/request-support/history", methods=["GET"])
@require_role("student")
def request_support_history():
    try:
        return jsonify({"requests": get_request_history(current_user().get("email", ""))})
    except Exception as e:
        print(f"Request History Error: {e}")
        return jsonify({"requests": []}), 500


@app.route("/request-support/status", methods=["POST"])
@require_role("student")
def request_support_status():
    try:
        payload = request.get_json(force=True) or {}
        result = update_request_status(payload.get("request_id"), current_user().get("email", ""))
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            "reply": str(e),
            "type": "request",
            "meta": None
        }), 400
    except Exception as e:
        print(f"Request Status Error: {e}")
        return jsonify({
            "reply": "Request status could not be updated right now.",
            "type": "request",
            "meta": None
        }), 500


@app.route("/admin/requests", methods=["GET"])
@require_role("administrative")
def admin_requests():
    try:
        return jsonify(get_admin_requests())
    except Exception as e:
        print(f"Admin Request Load Error: {e}")
        return jsonify({"requests": [], "stats": {}}), 500


@app.route("/admin/requests/update", methods=["POST"])
@require_role("administrative")
def admin_requests_update():
    try:
        payload = request.get_json(force=True) or {}
        result = admin_update_request(
            payload.get("request_id"),
            payload.get("status"),
            payload.get("admin_note"),
        )
        return jsonify(result)
    except ValueError as e:
        return jsonify({"message": str(e)}), 400
    except Exception as e:
        print(f"Admin Request Update Error: {e}")
        return jsonify({"message": "Admin update failed."}), 500


# ==============================================================================
# LOST & FOUND ROUTES (STUDENT ONLY & ADMIN ONLY)
# ==============================================================================

UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads", "lost_found")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


@app.route("/api/student/lost-found/categories", methods=["GET"])
@require_role("student")
def student_lf_categories():
    return jsonify({"categories": LF_CATEGORIES})


@app.route("/api/student/lost-found", methods=["POST"])
@require_role("student")
def student_submit_lost_found():
    try:
        user = current_user()
        image_url = ""

        # Parse data based on content type
        if request.is_json:
            data = request.get_json(silent=True) or {}
            image_url = data.get("image_url", "")
        else:
            data = request.form if request.form else (request.get_json(silent=True) or {})
            file = request.files.get("image") if request.files else None
            if file and file.filename:
                ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
                if ext in ALLOWED_IMAGE_EXTENSIONS:
                    filename = f"lf_{secrets.token_hex(6)}.{ext}"
                    filepath = os.path.join(UPLOAD_FOLDER, filename)
                    file.save(filepath)
                    image_url = f"/static/uploads/lost_found/{filename}"
            if not image_url:
                image_url = data.get("image_url", "")

        report_type = data.get("type", "lost")
        item_name = (data.get("item_name") or data.get("title") or "").strip()
        category = data.get("category", "Other")
        description = data.get("description", "").strip()
        location = data.get("location", "").strip()
        date_occurred = data.get("date_occurred", "")
        identifying_details = data.get("identifying_details", "").strip()

        if not item_name:
            return jsonify({"message": "Item name is required."}), 400

        report = create_report(
            report_type=report_type,
            item_name=item_name,
            category=category,
            description=description,
            location=location,
            date_occurred=date_occurred,
            identifying_details=identifying_details,
            image_url=image_url,
            student_email=user.get("email", ""),
            student_name=user.get("name", "Student"),
        )

        matched = bool(report.get("matched_report_id"))

        return jsonify({
            "message": f"{report_type.capitalize()} item report submitted successfully.",
            "report": report,
            "matched": matched
        }), 201

    except Exception as e:
        print(f"Lost & Found submit error: {e}")
        return jsonify({"message": f"Could not submit report: {e}"}), 500


@app.route("/api/student/lost-found/my-reports", methods=["GET"])
@require_role("student")
def student_my_reports():
    try:
        user = current_user()
        reports = get_student_reports(user.get("email", ""))
        return jsonify({"reports": reports})
    except Exception as e:
        print(f"My reports load error: {e}")
        return jsonify({"reports": []}), 500


@app.route("/api/student/lost-found/report/<report_id>", methods=["GET"])
@require_role("student")
def student_single_report(report_id):
    try:
        user = current_user()
        report = get_student_report_by_id(report_id, user.get("email", ""))
        if not report:
            return jsonify({"message": "Report not found or access denied."}), 404
        return jsonify({"report": report})
    except Exception as e:
        print(f"Single report load error: {e}")
        return jsonify({"message": "Error loading report."}), 500


@app.route("/api/student/notifications", methods=["GET"])
@require_role("student")
def student_notifications():
    try:
        user = current_user()
        notifications = get_student_notifications(user.get("email", ""))
        return jsonify({"notifications": notifications})
    except Exception as e:
        print(f"Notifications load error: {e}")
        return jsonify({"notifications": []}), 500


@app.route("/api/student/notifications/<notif_id>/read", methods=["POST"])
@require_role("student")
def student_mark_notification_read(notif_id):
    try:
        user = current_user()
        success = mark_notification_read(notif_id, user.get("email", ""))
        return jsonify({"success": success})
    except Exception as e:
        print(f"Mark notification error: {e}")
        return jsonify({"success": False}), 500


# ---------------------------------------------------------------------------
# Admin Lost & Found Management Routes
# ---------------------------------------------------------------------------

@app.route("/api/admin/lost-found", methods=["GET"])
@require_role("administrative")
def admin_lost_found():
    try:
        filter_type = request.args.get("type")
        filter_status = request.args.get("status")
        search = request.args.get("search")
        data = get_all_reports_admin(filter_type=filter_type, filter_status=filter_status, search=search)
        return jsonify(data)
    except Exception as e:
        print(f"Admin Lost & Found load error: {e}")
        return jsonify({"reports": [], "stats": {}, "settings": {}}), 500


@app.route("/api/admin/lost-found/update-status", methods=["POST"])
@require_role("administrative")
def admin_update_lost_found_status():
    try:
        payload = request.get_json(force=True) or {}
        report_id = payload.get("report_id")
        new_status = payload.get("status")
        collection_location = payload.get("collection_location")
        collection_instructions = payload.get("collection_instructions")
        admin_notes = payload.get("admin_notes")

        if not report_id or not new_status:
            return jsonify({"message": "Report ID and status are required."}), 400

        success, message, report = update_report_status_admin(
            report_id=report_id,
            new_status=new_status,
            collection_location=collection_location,
            collection_instructions=collection_instructions,
            admin_notes=admin_notes,
        )

        return jsonify({"message": message, "report": report}), 200 if success else 400
    except Exception as e:
        print(f"Admin status update error: {e}")
        return jsonify({"message": f"Error updating status: {e}"}), 500


@app.route("/api/admin/lost-found/verify-match", methods=["POST"])
@require_role("administrative")
def admin_verify_match():
    try:
        payload = request.get_json(force=True) or {}
        report_id = payload.get("report_id")
        action = payload.get("action", "approve")
        collection_location = payload.get("collection_location")
        collection_instructions = payload.get("collection_instructions")

        if not report_id:
            return jsonify({"message": "Report ID is required."}), 400

        success, message = verify_match_admin(
            report_id=report_id,
            action=action,
            collection_location=collection_location,
            collection_instructions=collection_instructions,
        )

        return jsonify({"message": message, "success": success}), 200 if success else 400
    except Exception as e:
        print(f"Admin match verify error: {e}")
        return jsonify({"message": f"Error verifying match: {e}"}), 500


@app.route("/api/admin/lost-found/settings", methods=["POST"])
@require_role("administrative")
def admin_update_settings():
    try:
        payload = request.get_json(force=True) or {}
        settings = update_lf_settings(payload)
        return jsonify({"message": "Settings updated successfully.", "settings": settings})
    except Exception as e:
        print(f"Admin settings error: {e}")
        return jsonify({"message": f"Error: {e}"}), 500


# =========================================================================
# Academic Records & Insights Routes
# =========================================================================

@app.route("/api/student/academic/profile", methods=["GET"])
@require_role("student")
def student_academic_profile():
    try:
        user = current_user()
        email = user.get("email", "")
        profile = get_student_profile(email)
        return jsonify({"success": True, "profile": profile})
    except Exception as e:
        print(f"[AcademicProfile] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/folders", methods=["GET"])
@require_role("student")
def student_academic_folders():
    try:
        user = current_user()
        email = user.get("email", "")
        folders = get_student_folders_data(email)
        return jsonify({"success": True, "folders": folders})
    except Exception as e:
        print(f"[AcademicFolders] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/upload-document", methods=["POST"])
@require_role("student")
def student_academic_upload_document():
    try:
        user = current_user()
        email = user.get("email", "")
        if "file" not in request.files:
            return jsonify({"success": False, "message": "No file uploaded."}), 400

        file = request.files["file"]
        if not file or not file.filename:
            return jsonify({"success": False, "message": "No file selected."}), 400

        file_bytes = file.read()
        filename = file.filename
        content_type = file.content_type or ""
        folder = request.form.get("folder", "auto").strip().lower()
        title = request.form.get("title", "").strip()

        # Save document into student digital locker
        doc_record = save_uploaded_document(email, file_bytes, filename, folder=folder, title=title)
        assigned_folder = doc_record.get("folder", "other")

        # If it belongs to Folder 1 (Results & Marksheets) or Folder 2 (DMC), perform specific OCR
        if assigned_folder in ("results", "dmc"):
            success, msg, extracted_data = extract_academic_data_from_file(
                file_bytes, filename, content_type, target_folder=assigned_folder
            )
            profile = get_student_profile(email)
            existing_sems = profile.get("semesters", {})
            sem_detected = extracted_data.get("semester") or 1
            is_duplicate = str(sem_detected) in existing_sems
            existing_record = existing_sems.get(str(sem_detected))

            # Automatically pre-save if valid details extracted so records are never out-of-sync
            if extracted_data and (extracted_data.get("subjects") or extracted_data.get("sgpa") or extracted_data.get("semester")):
                confirm_and_save_marksheet(email, doc_record.get("id"), extracted_data, doc_type=assigned_folder)
                profile = get_student_profile(email)

            return jsonify({
                "success": True,
                "action_required": "confirm_marksheet",
                "doc_type": assigned_folder,
                "doc": doc_record,
                "extracted_data": extracted_data,
                "is_duplicate": is_duplicate,
                "existing_record": existing_record,
                "profile": profile,
                "message": f"{'Results & Marksheet' if assigned_folder == 'results' else 'DMC'} uploaded and processed! Review details below.",
            })

        # Folder 3 (Other Documents) saves directly
        profile = get_student_profile(email)
        return jsonify({
            "success": True,
            "action_required": "none",
            "doc_type": "other",
            "doc": doc_record,
            "profile": profile,
            "message": "Document saved to Other Documents locker.",
        })
    except Exception as e:
        print(f"[AcademicUploadDoc] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/confirm-marksheet", methods=["POST"])
@require_role("student")
def student_academic_confirm_marksheet():
    """
    Saves verified academic record after student reviews the confirmation modal.
    Cleanly merges Results and DMCs into the same semester record without duplicates.
    """
    try:
        user = current_user()
        email = user.get("email", "")
        payload = request.get_json(force=True) or {}
        doc_id = payload.get("doc_id", "")
        doc_type = payload.get("doc_type") or "dmc"
        marksheet_data = payload.get("marksheet_data", {})

        if not marksheet_data or not marksheet_data.get("semester"):
            return jsonify({"success": False, "message": "Invalid marksheet data."}), 400

        updated_profile = confirm_and_save_marksheet(email, doc_id, marksheet_data, doc_type=doc_type)
        sem_num = marksheet_data.get("semester")

        return jsonify({
            "success": True,
            "message": f"Semester {sem_num} academic record verified and updated!",
            "profile": updated_profile,
        })
    except Exception as e:
        print(f"[AcademicConfirmMarksheet] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/document/<doc_id>", methods=["DELETE"])
@require_role("student")
def student_academic_delete_document(doc_id):
    try:
        user = current_user()
        email = user.get("email", "")
        success = delete_student_document(email, doc_id)
        if not success:
            return jsonify({"success": False, "message": "Document not found."}), 404
        profile = get_student_profile(email)
        return jsonify({"success": True, "message": "Document deleted successfully.", "profile": profile})
    except Exception as e:
        print(f"[AcademicDeleteDoc] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/upload-ocr", methods=["POST"])
@require_role("student")
def student_academic_upload_ocr():
    # Backward compatibility with existing endpoint
    return student_academic_upload_document()


@app.route("/api/student/academic/save-record", methods=["POST"])
@require_role("student")
def student_academic_save_record():
    try:
        user = current_user()
        email = user.get("email", "")
        payload = request.get_json(force=True) or {}
        updated_profile = add_or_update_semester_record(email, payload)
        return jsonify({"success": True, "profile": updated_profile})
    except Exception as e:
        print(f"[AcademicSaveRecord] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/record/<int:sem>", methods=["DELETE"])
@require_role("student")
def student_academic_delete_record(sem):
    try:
        user = current_user()
        email = user.get("email", "")
        updated_profile = delete_semester_record(email, sem)
        return jsonify({"success": True, "profile": updated_profile})
    except Exception as e:
        print(f"[AcademicDeleteRecord] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/performance-analysis", methods=["GET"])
@require_role("student")
def student_academic_performance_analysis():
    """
    Dynamic Semester-wise Academic Performance Analysis.
    Supports optional query parameter 'sem' or 'semester'.
    """
    try:
        user = current_user()
        email = user.get("email", "")
        sem_param = request.args.get("sem") or request.args.get("semester")
        selected_sem = int(sem_param) if sem_param and str(sem_param).strip().isdigit() else None
        analysis = generate_performance_analysis(email, selected_semester=selected_sem)
        return jsonify({"success": True, "analysis": analysis})
    except Exception as e:
        print(f"[AcademicPerformanceAnalysis] Error: {e}")
        return jsonify({"success": False, "message": str(e)}), 500


@app.route("/api/student/academic/chat", methods=["POST"])
@require_role("student")
def student_academic_chat():
    try:
        user = current_user()
        email = user.get("email", "")
        payload = request.get_json(force=True) or {}
        query = payload.get("query", "")
        chat_history = payload.get("history", [])

        if not query:
            return jsonify({"success": False, "reply": "Please ask a question."}), 400

        result = chat_academic_mentor(email, query, chat_history)
        return jsonify({"success": True, **result})
    except Exception as e:
        print(f"[AcademicChat] Error: {e}")
        return jsonify({"success": False, "reply": f"Error: {e}"}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
