from collections import OrderedDict
from smks_core.logging import LOGGER
from ._abstract_naming_convention import NamingConvention
# from . import NamingConventionsManager


# @NamingConventionsManager.register_convention
class Rabbids(NamingConvention):

    def __init__(self):
        super(Rabbids, self).__init__()
        # self.name = 'rabbids'

    @property
    def sides(self):
        return {
            'left': 'L',
            'right': 'R',
            'middle': '',
            None: '',
        }

    @property
    def types(self):
        return {
            'controller': 'c',
            'group': '',
            'transform': 'root',
            'locator': 'loc',
            'mesh': 'msh',
            'nurbsCurve': 'crv',
            'nurbsSurface': 'surf',
            'addDoubleLinear': 'adl',
            'setRange': 'sr',
            'multDoubleLinear': 'mdl',
            'multiplyDivide': 'md',
            'pointOnCurveInfo': 'poci',
            'reverseSurface': 'rs',
            'curveInfo': 'ci',
            'ramp': 'ramp',
            'place2dTexture': 'p2t',
            'blendShape': 'bsNode',
            'input_bs': 'input_bs',
            'output_bs': 'output_bs',
        }

    @property
    def attributes(self):
        return {}

    @property
    def sets(self):
        return {
            'global_set': 'set_all',
            'all_controllers': 'ctrl_all',
        }

    @property
    def special_core_names(self):
        """
        :return: dict of defined special core names
        :rtype: dict
        """
        return OrderedDict([
            (self.CoreElement.ROOT_GROUP, 'ALL'),
            (self.CoreElement.ROOT, 'WORLD'),
            (self.CoreElement.WALK, 'WALK'),
            (self.CoreElement.FLY, 'FLY'),
        ])

    def get_core_controllers(self):
        """
        :return: dict of main controllers, use CoreElement enum as keys
        :rtype: dict
        """
        controllers = OrderedDict()
        for key, value in list(self.special_core_names.items()):
            controllers[key] = value
        return controllers

    def get_name(self, core_name, item_type, side=None, extra_part=''):
        LOGGER.info('core_name: {}'.format(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = self.get_core_name(core_name)
        LOGGER.info('side_particle: {}'.format(side_particle))
        LOGGER.info('core_name: {}'.format(core_name))
        LOGGER.info('type_particle: {}'.format(type_particle))
        if core_name == 'WORLD':
            side_particle = ''
            type_particle = ''
        if item_type == 'transform':
            # Remove controller particle from core name
            core_name = core_name.replace(
                '{}_'.format(self.get_item_type_particle('controller')),
                ''
            )
        return '_'.join(
            [_f for _f in [type_particle, core_name, side_particle] if _f])
