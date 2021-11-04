import logging
import sys

SPACE = ' ' * 4


def get_smks_core_logger(logger_name='smks_core'):
    logger = logging.getLogger(logger_name)

    if not len(logger.handlers):
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '[{}] [%(levelname)s] -> %(message)s'.format(logger_name))
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.setLevel(logging.DEBUG)
    return logger


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = '{}{}{}'.format(SPACE * (i + o), message, suffix)
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)
