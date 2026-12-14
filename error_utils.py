# Week 6: Central error handling and logging
import logging
import os
import uuid
from flask import render_template, url_for
from werkzeug.exceptions import HTTPException

LOG_DIR = os.environ.get("NOTES_LOG_DIR", "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")


def get_error_logger() -> logging.Logger:
    logger = logging.getLogger("notes_app_errors")
    logger.setLevel(logging.ERROR)
    logger.propagate = False

    if not logger.handlers:
        os.makedirs(LOG_DIR, exist_ok=True)
        file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(message)s"
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


def register_error_handlers(app):
    logger = get_error_logger()

    @app.errorhandler(404)
    def not_found(error):
        return (
            "<h1>404 Not Found</h1>"
            "<p>The page you requested could not be found.</p>"
            f'<p><a href="{url_for("index")}">Return to Notes</a></p>',
            404,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            if error.code != 403:
                return error
            return (
                "<h1>403 Forbidden</h1>"
                "<p>You do not have permission to access this page.</p>"
                f'<p><a href="{url_for("index")}">Return to Notes</a></p>',
                403,
            )

        req_id = f"req-{uuid.uuid4().hex[:8]}"
        logger.exception("Unhandled error id=%s", req_id)
        return (
            "<h1>Something Went Wrong</h1>"
            "<p>An unexpected error occurred. Please try again later.</p>"
            f"<p>Reference ID: {req_id}</p>",
            500,
        )