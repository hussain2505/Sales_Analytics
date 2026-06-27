from functools import wraps
from flask import session, redirect, url_for, flash, request


def login_required(view):
    """Redirects to the login page (preserving the intended destination)
    if there is no logged-in user in the session."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped_view
