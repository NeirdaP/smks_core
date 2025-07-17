import pymel.core as pm
from maya import cmds

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.indent import Indent
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders._maya_rig_builder import (
    _MayaRigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import LimbAttribute
from smks_core.src.pymonk.core.exceptions.shapes import ShapePresetError, ShapeTypeError
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
from smks_core.src.maya.nodes.dag.shapes.enums import MayaShapeType


class SkinProxyRigBuilder(_MayaRigBuilder):

    def __init__(self, limb):
        super().__init__(limb)
        self._items = []
        self._shape_preset = ShapePreset.SQUARE
        self._pre_inter = 0
        self._post_inter = 0
        self._name = 'new'
        self.skin_proxy = None
        # _core_name = self.name_args.get('core_name')
        # self.name_args['core_name'] = f'{_core_name}_skin_proxy'
        # LOGGER.info(f'self.name_args: {self.name_args}')

    # region Properties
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

    @staticmethod
    def check_curve_items(curve_items):
        if not curve_items:
            raise RuntimeError('No curve items.')
        if len(curve_items) < 2:
            raise RuntimeError('No enough curve items.')
        for curve_item in curve_items:
            orient = pm.xform(curve_item, q=True, ws=True, ro=True)
            LOGGER.debug(f'{curve_item}: {orient}')
    # endregion

    # region Public Methods
    @undoable
    @log_build
    def build(self):
        LOGGER.info(f'self.naming.core_name: {self.naming.core_name}')

        self._create_groups()

        curve_items = self._get_curve_items()
        LOGGER.info(f'curve_items: {curve_items}')
        self._create_loft(curve_items)

        pm.select(cl=True)
        self._apply_skin_deformation()

        return self.skin_proxy

    def move_item(self, item, inter, sign):
        """
        Move given item along a vector calculated from aim_vector, inter and
        sign values.
        Args:
            item:
            inter:
            sign:

        Returns:

        """
        LOGGER.info(f'inter: {inter}')
        LOGGER.info(f'sign: {sign}')
        aim_vector = self.limb.aim_vector
        LOGGER.info(f'aim_vector: {aim_vector} (type: {type(aim_vector)})')
        move_vector = [float(_) * float(inter) * sign for _ in aim_vector]
        LOGGER.info(f'move_vector: {move_vector}')
        LOGGER.info(f'item: {item}')
        pm.move(*move_vector, item, objectSpace=True, relative=True)
    # endregion

    # region Private Methods
    def _create_groups(self):
        self._initialize_limb_system_grp()
        self.skin_proxy_system_grp = self._create_group('skin_proxy_system',
                                                        self.limb_system_grp)
        self.build_grp = self._create_group('build',
                                            self.skin_proxy_system_grp)

    def _create_proxy_curve_item(self, joint, i):
        LOGGER.debug(f'Creating proxy_curve_item from {joint}...')
        matrix = pm.xform(joint, q=True, ws=True, matrix=True)
        scale = [joint.radius.get() * .5] * 3
        LOGGER.info(f'self.naming: {self.naming}')
        curve_item = self._create_preset_curve(
                extra_part=f'skin_proxy_build_{i}',
                shape_direction=self.limb.aim_vector,
                shape_preset=self.shape_preset,
                matrix=matrix,
                scale=scale,
                parent=self.build_grp)
        LOGGER.debug(f'curve_item: {curve_item}')

        # check shapes
        shapes = curve_item.getShapes()
        if not shapes:
            raise RuntimeError(f'curve_item {curve_item} has no shape')
        for shape in shapes:
            if shape.type() != MayaShapeType.NURBS_CURVE.value:
                raise ShapeTypeError(f"Expected shapes of type "
                                     f"{MayaShapeType.NURBS_CURVE}, "
                                     f"got '{shape}' of type {type(shape)}")
        orient = pm.xform(curve_item, q=True, ws=True, ro=True)
        LOGGER.debug(f'{curve_item}: {orient}')
        return curve_item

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
                count += 1
                if sign:
                    self.move_item(curve_item, inter=option, sign=sign)
                curve_items.append(curve_item)
        return curve_items

    def _create_skin_cluster(self):
        """
        Apply skinCluster deformation to self.skin_proxy.
        """
        name = self.limb.naming_convention.get_name(self.limb.unique_label,
                                                    MayaDgType.SKIN_CLUSTER,
                                                    side=self.limb.side)
        return pm.skinCluster(self.items, self.skin_proxy, tsb=True,
                              maximumInfluences=1, n=name)

    def _improve_skin_weights(self, skin_cluster):
        """
        Set optimized skinWeights.
        Args:
            skin_cluster: skin proxy skinCluster node.

        Returns:

        """
        if not pm.objExists(skin_cluster):
            raise ValueError(f'Expected skin_cluster, got: {skin_cluster}')

        skin_proxy = self.skin_proxy
        if not pm.objExists(skin_proxy):
            raise ValueError(f'Expected skin_proxy, got: {skin_proxy}')

        vertices = pm.ls(f'{skin_proxy}.vtx[*]', flatten=True)
        if not vertices:
            raise ValueError(f'Expected vertices, got: {vertices}')

        LOGGER.info(f'vertices: {vertices}')
        start = 0
        end = 0
        for i, joint in enumerate(self.items):
            if end:
                start = end + 1
            end = start + 4

            if start >= len(vertices):
                LOGGER.warning('Start index beyond vertex list. Breaking loop.')
                break

            loop = vertices[start:min(end + 1, len(vertices))]
            if not loop:
                LOGGER.warning(f'No vertices found for joint {joint}')
                continue

            if not pm.objExists(joint):
                LOGGER.warning(f'Joint does not exist: {joint}')
                continue

            LOGGER.info(f'start: {start}')
            LOGGER.info(f'end: {end}')
            loop = vertices[start:end + 1]
            LOGGER.info(f'skin_cluster: {skin_cluster}')
            LOGGER.info(f'loop: {loop}')
            LOGGER.info(f'joint: {joint}')
            pm.skinPercent(skin_cluster, loop, transformValue=[(joint, 1)])

    def _apply_skin_deformation(self):
        """
        Apply skinCluster deformation and set optimized skinWeights.
        """
        skin_cluster = self._create_skin_cluster()
        LOGGER.info(f'skin_cluster: {skin_cluster}')
        self._improve_skin_weights(skin_cluster)

    def _check_inputs(self):
        # Check if queried base_shape is valid
        if self.shape_preset not in (ShapePreset.CIRCLE, ShapePreset.SQUARE):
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
        name = self.limb.naming_convention.get_name(
                self.limb.unique_label,
                MayaDgType.LOFT,
                extra_part='skin_proxy',
                side=self.limb.side)
        nodes = pm.loft(curve_items, degree=1, sectionSpans=1, polygon=1,
                        autoReverse=True, reverseSurfaceNormals=False, n=name)
        self.skin_proxy = nodes[0]
        self.connect_multi(self.skin_proxy, LimbAttribute.SYSTEM_NODES)
        LOGGER.debug(f'{ind.nt(2)}nodes: {nodes}')
        for node in nodes:
            if node.type() == MayaDgType.LOFT.value:
                connections = pm.listConnections(
                        node.outputSurface,
                        type=MayaDgType.NURBS_TESSELATE.value)
                for nurbs_tessellate in connections:
                    cmds.setAttr(f'{nurbs_tessellate}.format', 3)
                    cmds.setAttr(f'{nurbs_tessellate}.polygonType', 1)
        pm.parent(self.skin_proxy, self.skin_proxy_system_grp)
    # endregion
