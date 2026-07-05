from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def send_email(payload: dict):

    logger.info(
        "Sending email to %s",
        payload.get("email"),
    )

    return {
        "status": "success",
    }


def resize_image(payload: dict):

    logger.info(
        "Resizing image %s",
        payload.get("image"),
    )

    return {
        "status": "success",
    }


def generate_report(payload: dict):

    logger.info(
        "Generating report %s",
        payload.get("report"),
    )

    return {
        "status": "success",
    }


def cleanup_logs(payload: dict):

    logger.info("Cleaning logs")

    return {
        "status": "success",
    }


JOB_REGISTRY = {

    "send_email": send_email,

    "resize_image": resize_image,

    "generate_report": generate_report,

    "cleanup_logs": cleanup_logs,

}