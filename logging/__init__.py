import logging

SPACE = ' ' * 4
BALISE = '=' * 80


class Indent(object):
    def __init__(self, base_indent):
        self.base_indent = base_indent

    def nt(self, i=0):
        return SPACE * (self.base_indent + i)


def get_smks_core_logger(logger_name='smks_core'):
    logger = logging.getLogger(logger_name)

    while len(logger.handlers):
        logger.removeHandler(logger.handlers[0])

    if not len(logger.handlers):
        # handler = logging.StreamHandler(sys.stdout)
        handler = logging.StreamHandler()
        # FORMAT = '[{}] [%(levelname)s] -> %(message)s'.format(logger_name)
        FORMAT = (
            '%(filename)s line %(lineno)s %(funcName)s() - %(levelname)s:'
            ' %(message)s')
        formatter = logging.Formatter(FORMAT)
        # logging.basicConfig(format=FORMAT)
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.propagate = 0
    else:
        print('Logger already has a handler.')

    logger.setLevel(logging.INFO)
    return logger


LOGGER = get_smks_core_logger()


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = '{}{}{}'.format(SPACE * (i + o), message, suffix)
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)
