from __future__ import annotations

# ─────────────────────────────────────────────────────────────
# Standard Libraries
import logging
import os
import shutil
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# Local Imports
from ._utils import _get_smks_core_logs_directory
from .constants import SPACE


# region Public Functions
def _get_smks_core_logger(logger_name="smks_core", file_handler=False):
    logger = logging.getLogger(logger_name)
    _remove_handlers(logger)

    if file_handler:
        log_file = _get_smks_core_logs_directory(logger_name)
        _rotate_log_file(log_file)
    else:
        log_file = None

    _add_handlers(logger, log_file)
    logger.setLevel(logging.INFO)
    return logger


def get_(amount: int) -> str:
    return SPACE * amount


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = f"{get_(i + o)}{prefix}{message}{suffix}"
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)
# endregion


# region Private Functions
def _remove_handlers(logger):
    while len(logger.handlers):
        logger.removeHandler(logger.handlers[0])


def _rotate_log_file(log_file: Path):
    """Rotate log file if it exists"""
    if log_file.exists():
        timestamp = datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
        backup_file = str(log_file).replace(".txt", f"_{timestamp}.txt")
        print(f"Rotating old log: {log_file} -> {backup_file}")
        try:
            shutil.move(log_file, backup_file)
        except Exception as e:
            print(str(e))


def _add_file_handler(logger: logging.Logger, console_format, log_file):
    print(f"Setting file_handler: {log_file}")
    file_handler = logging.FileHandler(log_file)
    file_formatter = logging.Formatter(console_format)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)


def _add_handlers(logger, log_file: Path | None=None):
    amount = len(logger.handlers)
    if amount:
        plural = len(logger.handlers)
        print(f"Logger already has a {amount} handler{plural}.")
        return


    # Check if an AYON environment variable exists
    if os.getenv("AYON_VERSION") or os.getenv("AYON_BUNDLE_NAME"):
        # We are in Ayon. Let Ayon format it, don't add handlers.
        logger.propagate = True
    else:
        # Vanilla Maya. Add your own stream handler.
        logger.propagate = False
        # Console handler
        # console_format = ('%(asctime)s - '
        #                '%(filename)s line %(lineno)s %(funcName)s() - '
        #                '%(levelname)s:  %(message)s')
        console_format = "%(levelname)s: %(message)s"
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter(console_format)
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)

        if log_file:
            _add_file_handler(logger, console_format, log_file)
# endregion
