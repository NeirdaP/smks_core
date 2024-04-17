import getpass

from smks_core.logging import LOGGER


def get_current_user():
    """
    Return the current user using getpass.getuser().
    :return: current user
    :rtype: str
    """
    current_user = getpass.getuser()
    if current_user:
        LOGGER.debug("current_user: '{}'".format(current_user))
    else:
        raise RuntimeError("Can't get any current user name from "
                           "getpass.getuser().")
    return current_user
