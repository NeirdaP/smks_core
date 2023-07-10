import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.rigging.pymonk.builders.rig_builders.abstract_rig_builder import \
    AbstractRigBuilder
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import ShapePresetError, ShapeTypeError
from smks_core.utils.maya import decorators
from smks_core.rigging.shapes_lib import ShapePresets
from smks_core.utils.maya.shapes import MayaShapes


class SkinProxyBuilder(AbstractRigBuilder):

    def __init__(self, *args, **kwargs):
        super(SkinProxyBuilder, self).__init__(*args, **kwargs)
        self._items = []
        self._shape_preset = ShapePresets.SQUARE
        self._pre_inter = 0
        self._post_inter = 0
        self._name = 'new'
        self.skin_proxy = None
        # _core_name = self.name_args.get('core_name')
        # self.name_args['core_name'] = f'{_core_name}_skin_proxy'
        # LOGGER.info(f'self.name_args: {self.name_args}')

    @property
    def items(self):
        return self._items

    @items.setter
    def items(self, items):
        self._items = items

    @property
    def shape_preset(self):
        return self._shape_preset

    @shape_preset.setter
    def shape_preset(self, shape_preset):
        self._shape_preset = shape_preset

    @property
    def pre_inter(self):
        return self._pre_inter

    @pre_inter.setter
    def pre_inter(self, pre_inter):
        self._pre_inter = pre_inter

    @property
    def post_inter(self):
        return self._post_inter

    @post_inter.setter
    def post_inter(self, post_inter):
        self._post_inter = post_inter

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, name):
        self._name = name

    def _create_groups(self):
        self._initialize_limb_system_grp()
        self.skin_proxy_system_grp = self._create_group('skin_proxy_system',
                                                        self.system_grp)
        self.build_grp = self._create_group('build', self.skin_proxy_system_grp)

    def _create_proxy_curve_item(self, joint, i):
        LOGGER.debug(f'Creating proxy_curve_item from {joint}...')
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        scale = [joint.radius.get() * .5] * 3
        curve_item = self._create_preset_curve(
            f'skin_proxy_build_{i}', shape_direction=self.aim_vector,
            shape_preset=self.shape_preset, matrix=matrix, scale=scale,
            parent=self.build_grp)
        LOGGER.debug(f'curve_item: {curve_item}')

        # check shapes
        shapes = curve_item.getShapes()
        if not shapes:
            raise RuntimeError(f'curve_item {curve_item} has no shape')
        for shape in shapes:
            if pm.objectType(shape) != MayaShapes.NURBS_CURVE:
                raise ShapeTypeError(f"Expected shapes of type "
                                     f"{MayaShapes.NURBS_CURVE}, "
                                     f"got '{shape}' of type {type(shape)}")
        orient = pm.xform(curve_item, q=True, ws=True, ro=True)
        LOGGER.debug(f'{curve_item}: {orient}')
        return curve_item

    @staticmethod
    def check_curve_items(curve_items):
        if not curve_items:
            raise RuntimeError('No curve items.')
        if len(curve_items) < 2:
            raise RuntimeError('No enough curve items.')
        for curve_item in curve_items:
            orient = pm.xform(curve_item, q=True, ws=True, ro=True)
            LOGGER.debug(f'{curve_item}: {orient}')

    def move_item(self, item, inter, sign):
        """
        Move given item along a vector calculated from aim_vector, inter and sign
        values.
        :param item:
        :type item:
        :param inter:
        :type inter:
        :param sign:
        :type sign:
        :return:
        :rtype:
        """
        LOGGER.info(f'inter: {inter}')
        LOGGER.info(f'sign: {sign}')
        LOGGER.info(f'self.aim_vector: {self.aim_vector} (type: '
                    f'{type(self.aim_vector)})')
        move_vector = [float(_) * float(inter) * sign for _ in self.aim_vector]
        LOGGER.info(f'move_vector: {move_vector}')
        LOGGER.info(f'item: {item}')
        pm.move(*move_vector, item, objectSpace=True, relative=True)

    def _get_curve_items(self):
        """
        Create a curve for each item base on self.shape_preset
        :return: new curve transforms
        :rtype: list
        """
        items = self.items
        name = self.name

        curve_items = []
        count = 0

        for i, item in enumerate(items):
            for option, sign in ((self.pre_inter, -1), (True, None),
                                 (self.post_inter, 1)):
                if not option:
                    continue
                _name = f'{name}_{count}'
                if sign == -1:
                    _name = f'{_name}_pre'
                elif sign == 1:
                    _name = f'{_name}_post'
                curve_item = self._create_proxy_curve_item(item, i)
                LOGGER.info(f'curve_item: {curve_item}')
                count += 1
                if sign:
                    self.move_item(curve_item, inter=option, sign=sign)
                curve_items.append(curve_item)
        LOGGER.debug(f'curve_items: {curve_items}')
        return curve_items

    def _create_skin_cluster(self):
        """
        Apply skinCluster deformation to self.skin_proxy.
        """
        name = self.naming_convention.get_name(self.limb_name, 'skinCluster',
                                               side=self.side_name)
        return pm.skinCluster(self.items, self.skin_proxy, tsb=True,
                              maximumInfluences=1, n=name)

    def _improve_skin_weights(self, skin_cluster):
        """
        Set optimized skinWeights.
        :param skin_cluster: skin proxy skinCluster node.
        :type skin_cluster: pm.nt.SkinCluster
        """
        ind = Indent(0)
        vertices = pm.ls(f'{self.skin_proxy}.vtx[*]', flatten=True)
        start = 0
        end = 0
        for i, joint in enumerate(self.items):
            LOGGER.info(f'{ind.nt(1)}joint [{i}]: {joint}')
            LOGGER.info(f'{ind.nt(1)}self.pre_inter [{i}]: {self.pre_inter}')
            LOGGER.info(f'{ind.nt(1)}self.post_inter [{i}]: {self.post_inter}')

            if end:
                start = end + 1
            end = start + 4
            LOGGER.info(f'{ind.nt(2)}start: {start}')
            LOGGER.info(f'{ind.nt(2)}end: {end}')
            loop = vertices[start:end + 1]
            LOGGER.info(f'{ind.nt(2)}loop: {loop}')
            LOGGER.info(f'{ind.nt(2)}Setting skinPercent for loop: {loop} on '
                        f'joint: '
                        f'{joint}')
            pm.skinPercent(skin_cluster, loop, transformValue=[(joint, 1), ])

    def _apply_skin_deformation(self):
        """
        Apply skinCluster deformation and set optimized skinWeights.
        """
        skin_cluster = self._create_skin_cluster()
        self._improve_skin_weights(skin_cluster)

    def _check_inputs(self):
        # Check if queried base_shape is valid
        if self.shape_preset not in (ShapePresets.CIRCLE, ShapePresets.SQUARE):
            raise ShapePresetError(f'shape_preset: \'{self.shape_preset}\' is '
                                   f'not valid.')

    def _create_loft(self, curve_items):
        """
        Create a loft geometry from given curve_items.
        :param curve_items: periodic curve transforms
        :type curve_items: list, tuple
        """
        ind = Indent(0)
        LOGGER.debug(f'Creating loft from {len(curve_items)} curve_items: '
                    f'{curve_items}')
        self.check_curve_items(curve_items)
        name = self.naming_convention.get_name(self.limb_name, 'loft',
                                               extra_part='skin_proxy',
                                               side=self.side_name)
        nodes = pm.loft(curve_items, degree=1, sectionSpans=1, polygon=1,
                        autoReverse=True, reverseSurfaceNormals=False, n=name)
        self.skin_proxy = nodes[0]
        self.pymel_limb.connect_multi_element(self.skin_proxy,
                                              AttributesEnum.SYSTEM_NODES)
        LOGGER.debug(f'{ind.nt(2)}nodes: {nodes}')
        for node in nodes:
            if pm.objectType(node) == 'loft':
                connections = pm.listConnections(node.outputSurface,
                                                 type='nurbsTessellate')
                for nurbs_tessellate in connections:
                    pm.setAttr(f'{nurbs_tessellate}.format', 3)
        pm.parent(self.skin_proxy, self.skin_proxy_system_grp)

    @decorators.undoable
    def build(self):
        self._create_groups()

        curve_items = self._get_curve_items()
        self._create_loft(curve_items)

        pm.select(cl=True)
        self._apply_skin_deformation()

        return self.skin_proxy

    def delete(self):
        pass
