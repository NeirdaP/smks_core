import logging

SPACE = ' ' * 4


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = '{}{}{}'.format(SPACE * (i + o), message, suffix)
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)
