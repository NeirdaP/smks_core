import logging
from smks_core.utils.maya import attributes, convert_geometries, xforms
import pymel.core as pm


class Specular(object):
    def __init__(self, controller):
        super(Specular, self).__init__()
        self.controller = controller

    #  __   __   __   __   ___  __  ___    ___  __
    # |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |    |  \ \__/ |    |___ |  \  |  | |___ .__/
    #  __     __  ___           ___
    # |  \ | /__`  |   /\  |\ |  |
    # |__/ | .__/  |  /~~\ | \|  |
    @property
    def side(self):
        return self.controller.side

    @property
    def radius(self):
        return self.controller.radius

    @property
    def primary_axis(self):
        return self.controller.primary_axis

    @property
    def secondary_axis(self):
        return self.controller.secondary_axis

    @property
    def eye_loc(self):
        return self.controller.eye_loc
