import os
import uuid
from functools import wraps

from flask import abort, current_app
from flask_login import current_user, login_required

# First bytes ("magic numbers") of allowed files. Checking these stops someone
# from renaming a harmful file to .pdf.
MAGIC = {
    "pdf": [b"%PDF"],
    "docx": [b"PK\x03\x04"],
    "doc": [b"\xd0\xcf\x11\xe0"],
}


def role_required(*roles):
    """Allow only logged-in users with one of the given roles."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator


def save_upload(file_storage):
    """Validate and save an uploaded file in the PRIVATE folder.
    Returns the stored (random) filename, or None if the file is not valid."""
    if not file_storage or not file_storage.filename:
        return None
    ext = file_storage.filename.rsplit(".", 1)[-1].lower() if "." in file_storage.filename else ""
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        return None
    head = file_storage.stream.read(8)
    file_storage.stream.seek(0)
    if not any(head.startswith(sig) for sig in MAGIC[ext]):
        return None
    stored_name = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], stored_name))
    return stored_name


def is_safe_next(url):
    """Only allow redirects to pages on our own site."""
    return bool(url) and url.startswith("/") and not url.startswith("//")
