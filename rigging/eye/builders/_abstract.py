import logging
from . import core
from smks_core.rigging import safe_duplicate


class Builder(core.Core):
    #  __   __        __  ___  __        __  ___  __   __
    # /  ` /  \ |\ | /__`  |  |__) |  | /  `  |  /  \ |__)
    # \__, \__/ | \| .__/  |  |  \ \__/ \__,  |  \__/ |  \
    def __init__(self, controller):
        super(Builder, self).__init__(controller)

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    def create_rig(self):
        logging.info('Creating rig {}'.format(self.__class__.__name__))
        self._bind_skin()

    def add_ffd(self):
        logging.info('Adding Ffd {}'.format(self.__class__.__name__))
        self._assign_ffd()

    def create_uv_msh(self):
        logging.info('Creating UV msh {}'.format(self.__class__.__name__))
        self.uv_msh = safe_duplicate.safe_duplicate(self.system_msh)
