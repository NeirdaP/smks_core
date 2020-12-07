import logging


class NamingConvention(object):
    def __init__(self):
        super(NamingConvention, self).__init__()
        self.name = 'supamonks'

    @property
    def sides(self):
        return {
            'front': 'f',
            'back': 'b',
            'left': 'l',
            'right': 'r',
            'middle': 'c',
            None: '',
        }

    @property
    def types(self):
        return {
            'locator': 'loc',
            'joint': 'skin',
            'camera': 'cam',
            'skin_joint': 'skin',
            'base_joint': 'jnt',
            'mesh': 'msh',
            'nurbsSurface': 'surf',
            'nurbsCurve': 'crv',
            'group': 'grp',
            'guide': 'guide',
            'transform': 'null',
            'controller': 'anim',
            'rivet': 'rvt',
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
        return {
            'reset': 'resetAttr',
            'skin': 'skin_dict',
            'multiply': 'mult',
            'roll': 'auto_roll',
        }

    @property
    def sets(self):
        return {
            'all_controllers': 'all_anim_set',
        }

    @property
    def core_names(self):
        return {
            'root_controller': 'position',
            'root_sub_controller': 'traj',
            'fly': 'fly',
        }

    def get_side_particle(self, side):
        if side not in self.sides:
            raise RuntimeError(
                'No definition of side {} in current naming convention. '
                'Valid sides are: {}'
                .format(side, self.sides.keys()))
        return self.sides.get(side)

    def get_core_name(self, core_name):
        if core_name not in self.core_names:
            logging.error(
                'No definition of core_name {} in current naming convention. '
                'Registered core_names are: {}'
                .format(core_name, self.core_names.keys()))
            return core_name
        return self.core_names.get(core_name)

    def get_item_type_particle(self, item_type):
        if item_type not in self.types:
            raise RuntimeError(
                'No definition of item_type "{}" in current naming convention.'
                ' Valid types are: {}'.format(
                    item_type, self.types.keys()))
        return self.types.get(item_type)

    def get_attr_type_particle(self, attr_type):
        if attr_type not in self.attributes.keys():
            raise RuntimeError(
                'No definition of item_type "{}" in current naming convention.'
                ' Valid attributes are: {}'.format(
                    attr_type, self.attributes.keys()))
        return self.attributes.get(attr_type)

    def get_set_type_particle(self, set_type):
        if set_type not in self.sets.keys():
            raise RuntimeError(
                'No definition of item_type "{}" in current naming convention.'
                ' Valid sets are: {}'.format(
                    set_type, self.sets.keys()))
        return self.sets.get(set_type)

    def get_name(self, core_name, item_type, side=None):
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = str(core_name)
        logging.debug('side_particle: {}'.format(side_particle))
        logging.debug('core_name: {}'.format(core_name))
        logging.debug('type_particle: {}'.format(type_particle))
        return '_'.join(
            filter(None, [side_particle, core_name, type_particle]))

    def get_attr_name(self, att_type):
        return self.get_attr_type_particle(att_type)

    def get_set_name(self, set_type):
        return self.get_set_type_particle(set_type)

    def get_side(self, name):
        sides = []
        for _ in name.split('_'):
            if _ in self.sides.values():
                sides.append(_)
        if not sides:
            raise RuntimeError(
                'Unable to get side from name "{}"'.format(name))
        if len(sides) > 1:
            raise RuntimeError(
                'More than one side has been found from name "{}"'.format(
                    name))

        return self.sides.keys()[
            self.sides.values().index(sides[0])]


class RabbidsConvention(NamingConvention):
    def __init__(self):
        super(RabbidsConvention, self).__init__()
        self.name = 'rabbids'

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
    def core_names(self):
        return {
            'root_controller': 'WORLD',
            'root_sub_controller': 'WALK',
            'fly': 'FLY',
        }

    def get_name(self, core_name, item_type, side=None):
        logging.info('core_name: {}'.format(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = self.get_core_name(core_name)
        logging.info('side_particle: {}'.format(side_particle))
        logging.info('core_name: {}'.format(core_name))
        logging.info('type_particle: {}'.format(type_particle))
        if core_name == 'WORLD':
            side_particle = ''
            type_particle = ''
        return '_'.join(
            filter(None, [type_particle, core_name, side_particle]))


def get_conventions():
    return (NamingConvention(), RabbidsConvention())


def get_convention_names():
    return [_.name for _ in get_conventions()]


def get_sides():
    return [
        None,
        'left',
        'right',
        'middle',
        'front',
        'back',
    ]
