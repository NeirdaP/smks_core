import logging


_SPACE = ' ' * 4
_BALISE = '=' * 80


class Indent(object):
    def __init__(self, base_indent):
        if not isinstance(base_indent, int):
            raise TypeError(
                'Expected an integer as base_indent, got {} ({})'.format(
                    base_indent, type(base_indent)))
        self.base_indent = base_indent

    @property
    def space(self):
        return ' ' * 4

    def nt(self, i=0):
        if not isinstance(i, int):
            raise TypeError(
                'Expected an integer as i, got {} ({})'.format(
                    i, type(i)))
        # print('SPACE: {} ({})'.format(SPACE, type(SPACE)))
        # print('self.base_indent: {} ({})'.format(
        #     self.base_indent, type(self.base_indent)))
        # print('i: {} ({})'.format(i, type(i)))

        if self.space is None:
            raise TypeError('self.space is None')
        return self.space * (self.base_indent + i)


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


def slog(message, prefix='', suffix='', i=0, o=0, logger=None):
    final_message = '{}{}{}'.format(SPACE * (i + o), message, suffix)
    if logger:
        logger.info(final_message)
    else:
        logging.info(final_message)


LOGGER = get_smks_core_logger()
SPACE = str(_SPACE)
BALISE = str(_BALISE)
