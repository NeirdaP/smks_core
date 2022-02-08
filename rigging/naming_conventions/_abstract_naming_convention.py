
class NamingConvention(object):

    class CoreElement:
        """
        Enum listing core elements (especially for special_core_names property)
        """
        ROOT, SUB_ROOT = 'root_controller', 'root_sub_controller'
        FLY, ROOT_GROUP = 'fly', 'root_grp'
        WALK = SUB_ROOT

    def __init__(self):
        # print('self: {}'.format(self))
        # print('NamingConvention: {}'.format(NamingConvention))
        if self is None:
            RuntimeError('Self is None')
        if NamingConvention is None:
            RuntimeError('NamingConvention ({}) is None'.format(
                NamingConvention))
        super(NamingConvention, self).__init__()
        # self.name = 'abstract'
        self.default_type_particle = 'item'
        self.type = 'naming_convention'

    def __repr__(self):
        return repr(self.__class__.__name__)

    @property
    def valid_sides(self):
        """
        Property that holds an ordered list of valid sides
        :return: ordered list of valid sides
        :rtype: list
        """
        return list(self.sides.keys())

    @property
    def name(self):
        return self.__class__.__name__

    @property
    def sides(self):
        """
        Returns a dict of naming convention valid side particle from given side
        :return: side particles dict for each valid side
        :rtype: dict
        """
        from collections import OrderedDict
        return OrderedDict(
            [
                (None, ''),
                ('left', 'l'),
                ('right', 'r'),
                ('middle', 'c'),
                ('front', 'f'),
                ('back', 'b'),
            ]
        )

    @property
    def types(self):
        """
        Returns a dict of name particle associated with each item type
        :return: mapping idct of item type based name particle
        :rtype: dict
        """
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
            'setRange': 'sr',
            'reverseSurface': 'rs',
            'multiplyDivide': 'md',
            'rivet': 'rvt',
            'addDoubleLinear': 'adl',
            'multDoubleLinear': 'mdl',
            'plusMinusAverage': 'pma',
            'pointOnCurveInfo': 'poci',
            'curveInfo': 'ci',
            'ramp': 'ramp',
            'place2dTexture': 'p2t',
            'blendShape': 'bsNode',
            'input_bs': 'input_bs',
            'output_bs': 'output_bs',
            'loft': 'loft',
            'lattice': 'ffd',
            'reverse': 'rvs',
        }

    @property
    def attributes(self):
        """
        Returns a dict of attribute names for each specific rigging attribute
        :return: mapping dict of specific rigging attribute based name
        :rtype: dict
        """
        return {
            'reset': 'resetAttr',
            'skin': 'skin_dict',
            'multiply': 'mult',
            'roll': 'auto_roll',
        }

    @property
    def sets(self):
        """
        Returns a dict of set names for each specific rigging set
        :return: mapping dict of specific set names
        :rtype: dict
        """
        return {
            'all_controllers': 'all_anim_set',
        }

    @property
    def special_core_names(self):
        """
        :return: OrderedDict of defined special core names,
        ordered by depth (first is root)
        :rtype: OrderedDict
        """
        from collections import OrderedDict
        return OrderedDict([
            (self.CoreElement.ROOT_GROUP, 'root'),
            (self.CoreElement.ROOT, 'position'),
            (self.CoreElement.WALK, 'traj'),
            (self.CoreElement.FLY, 'fly'),
        ])

    def get_core_controllers(self):
        """
        :return: dict of main controllers, use CoreElement enum as keys
        :rtype: dict
        """
        from collections import OrderedDict
        controllers = OrderedDict()
        for key, value in self.special_core_names.items():
            controllers[key] = "{}_{}_{}".format(
                self.sides['middle'], value, self.types["controller"]
            )
        return controllers

    def get_side_particle(self, side):
        """
        :return: side text particle
        :rtype: str
        """
        if side not in self.sides:
            raise RuntimeError(
                'No definition of side {} in current naming convention. '
                'Valid sides are: {}'
                .format(side, self.sides.keys()))
        return self.sides.get(side)

    def get_special_core_name(self, core_name):
        """
        :return: special_core_name if defined, otherwise core_name
        :rtype: str
        """
        return self.special_core_names.get(core_name, core_name)

    def get_item_type_particle(self, item_type):
        if item_type not in self.types:
            message = (
                'No definition of item_type "{}" in current naming convention.'
                ' Valid types are: {}'.format(
                    item_type, self.types.keys()))
            # raise RuntimeError(message)
            print(message)
        return self.types.get(item_type, self.default_type_particle)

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

    def get_name(self, core_name, item_type, side=None, extra_part=''):
        """
        :return:
        :rtype: string
        """
        core_name = self.get_special_core_name(str(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        side = self.get_side(core_name)
        side_prefix = '{}_'.format(side)
        if core_name.startswith(side_prefix):
            core_name = core_name.replace(side_prefix, '')

        return '_'.join(filter(None, [
            side_particle, core_name, extra_part, type_particle]))

    def get_attr_name(self, att_type):
        """
        Return attribute name from givn attribute type
        :return: attribute name
        :rtype: string
        """
        return self.get_attr_type_particle(att_type)

    def get_set_name(self, set_type):
        """
        Return set name from given set type
        :return: set name
        :rtype: string
        """
        return self.get_set_type_particle(set_type)

    def get_side(self, name):
        """
        Return side name part
        :return: side part
        :rtype: string
        """
        sides = []
        names = name.split('_')
        for n in names:
            sides.extend(
                key for key, value in self.sides.items() if n == value)

        if len(sides) > 1:
            raise RuntimeError(
                'More than one side has been found from name "{}"'.format(name)
            )

        return sides[0] if sides else None

    def get_core_name(self, name):
        """
        Return core name parts as a string, joined by _
        :return: core name
        :rtype: string
        """
        core_parts = []
        for _ in name.split('_'):
            if _ not in self.sides.values() and _ not in self.types.values():
                core_parts.append(_)

        if not core_parts:
            raise RuntimeError(
                "Unable to get anything else than side or type parts from name"
                ": '{}'".format(name)
            )

        return '_'.join(core_parts)

    def get_type_part(self, name):
        """
        Get name part associated with given name
        :return: type part
        :rtype: string
        """
        type_parts = []
        for _ in name.split('_'):
            if _ not in self.sides.values() and _ in self.types.values():
                type_parts.append(_)

        if not type_parts:
            raise RuntimeError(
                "Unable to get anything else than side or core parts from name"
                ": '{}'".format(name))

        if len(type_parts) > 1:
            print(
                'Expected a single Type Part, got: {}. Using the last one only'
                .format(type_parts))
            type_parts = type_parts[-1:]

        return '_'.join(type_parts)
