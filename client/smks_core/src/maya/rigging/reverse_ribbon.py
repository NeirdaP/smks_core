import copy

from smks_core.src.exceptions import NormalError
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.maths import get_coordinates_average

# Maya
from maya import cmds, mel

# Core - Maya
from smks_core.src.pymel.core.nodes.dag.xforms.utils import \
    get_distance_between_items
from smks_core.src.maya.rigging.constants import UP_DICT
from smks_core.src.maya.rigging.ribbon_tools import get_uv_coordinates


class ReverseRibbon:
    """docstring for ClassName"""
    @staticmethod
    def _get_average_position(item1, item2):
        """ Return an average position."""
        return get_coordinates_average([
            cmds.xform(item1, q=True, ws=True, t=True),
            cmds.xform(item2, q=True, ws=True, t=True)])

    @staticmethod
    def _get_projected_position(projected_position, projection_center):
        projected_pos = cmds.xform(projected_position, q=True, ws=True, t=True)
        center_pos = cmds.xform(projection_center, q=True, ws=True, t=True)
        proj_offset = [a - b for a, b in zip(projected_pos, center_pos)]
        result_pos = [a - b for a, b in zip(center_pos, proj_offset)]
        LOGGER.debug(
            'Returning projected position\n{0}from point: {1}\n{0}through '
            'center {2}\n{0}{0}{3}'.format(
                SPACE, projected_pos, center_pos, result_pos))
        return result_pos

    def __init__(self, items, base_name='', normal=(0, 0, 1), *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._items = items
        self._base_name = 'reverse_ribbon'
        if base_name:
            self._base_name = base_name

        self._normal = (0, 0, 1)
        self._up = (0, 1, 0)
        self._width = 0.04

        self._lines = []
        self._ribbon_geo = None

        self.create_nurbs_ribbon_from_items()
        self.create_follicles_from_items()

    @property
    def base_name(self):
        return self._base_name

    @property
    def items(self):
        return self._items

    @property
    def items_amount(self):
        return len(self._items)

    @property
    def width(self):
        return self._width

    @property
    def normal(self):
        return self._normal

    @property
    def up(self):
        up_dict = copy.deepcopy(UP_DICT)
        if self.normal not in up_dict:
            raise NormalError('Given normal has no definition in up_dict.')
        return up_dict.get(self.normal)

    @property
    def lines(self):
        return self._lines

    @property
    def ribbon_geo(self):
        return self._ribbon_geo

    @property
    def ribbon_shape(self):
        shapes = cmds.listRelatives(self.ribbon_geo, shapes=True)
        if not shapes:
            raise RuntimeError('No shape found from self.ribbon_geo {}'.format(
                self.ribbon_geo))
        if len(shapes) > 1:
            raise RuntimeError(
                'More than one shape found from self.ribbon_geo {}'.format(
                    self.ribbon_geo))
        return shapes[0]

    def create_poly_ribbon_from_items(self, unite=False):
        """Create ribbon from items."""
        sizes = []
        planes = []
        merge_squences = [(1, 0), (3, 2)]
        height = 0.02
        for i, item in enumerate(self.items):

            LOGGER.debug("{}- {}: {}".format(SPACE, i, item))
            item_short = item.split('|')[-1]
            LOGGER.debug("{}item_short: {}".format(SPACE * 2, item_short))
            last_index = int(i) - 1
            next_index = int(i) + 1
            if last_index < self.items_amount:
                last_index = int(i)
            if next_index > self.items_amount - 1:
                next_index = int(i)
            LOGGER.debug('{}last_index: {}'.format(SPACE * 2, last_index))
            LOGGER.debug('{}next_index: {}'.format(SPACE * 2, next_index))

            last_item = self.items[last_index]
            next_item = self.items[next_index]
            LOGGER.debug('{}last_item: {}'.format(SPACE * 2, last_item))
            LOGGER.debug('{}next_item: {}'.format(SPACE * 2, next_item))

            plane_size = get_distance_between_items(last_item, next_item)
            LOGGER.debug('{}plane_size: {}'.format(SPACE * 3, plane_size))
            if sizes and not plane_size:
                plane_size = sizes[-1]

            matrix = cmds.xform(item, q=True, ws=True, matrix=True)
            name = f'{item_short}_geo'
            new_plane, plane_node = cmds.polyPlane(w=plane_size, h=height,
                                                 sx=1, sy=1, ax=self.normal,
                                                 cuv=2, ch=1, n=name)
            cmds.xform(new_plane, ws=True, matrix=matrix)

            if i:
                last_plane = planes[-1]
                for last_vi, new_vi in merge_squences:
                    last_vtx = '{}.vtx[{}]'.format(last_plane, last_vi)
                    new_vtx = '{}.vtx[{}]'.format(new_plane, new_vi)

                    cmds.select(last_vtx, new_vtx, r=True)
                    mel.eval('MergeToCenter')

            planes.append(new_plane)
            sizes.append(plane_size)

        if unite:
            ribbon_geo = cmds.polyUnite(
                planes,
                n='_'.join([self.base_name, 'ribbon', 'geo']),
                ch=False)
            LOGGER.debug('ribbon_geo: {}'.format(ribbon_geo))
            cmds.polyMergeVertex(d=0.0001, ch=False)
            cmds.select(clear=True)
            return [ribbon_geo]
        else:
            return planes

    def _loft_lines(self):
        self._ribbon_geo = cmds.loft(
            self.lines, ch=False, rn=False, ar=True,
            n='_'.join([self.base_name, 'loft', 'geo']))
        cmds.select(clear=True)
        cmds.delete(self.lines)
        self._lines = []
        return self.ribbon_geo

    def _create_line(self, center_item, relative_item, projected=False):
        """
        Create a new line item at projected position from relative_item's
        position through center_item's position.
        """
        matrix = cmds.xform(center_item, q=True, ws=True, matrix=True)
        first_point = [_ * self.width for _ in self.up]
        second_point = [-_ for _ in first_point]
        new_line = cmds.curve(
            d=1, p=[first_point, second_point], k=(0, 1),
            n='_'.join([self.base_name, str(len(self.lines) + 1), 'crv']))
        cmds.xform(new_line, ws=True, matrix=matrix)
        position = self._get_average_position(center_item, relative_item)
        if projected:
            position = self._get_projected_position(relative_item, center_item)
        LOGGER.debug(
            'Setting {} position to: {}'.format(new_line, position))
        cmds.xform(new_line, ws=True, t=position)
        self._lines.append(new_line)
        return new_line

    def create_nurbs_ribbon_from_items(self):
        self._lines = []
        last_index = self.items_amount - 1
        if len(self.items) < 2:
            raise IndexError('Need at least 2 items to build ribbon from')
        for i, item in enumerate(self.items):
            if i == 0:
                self._create_line(item, self.items[i + 1], projected=True)
            if i == last_index:
                self._create_line(item, self.items[i - 1], projected=True)
            if i < last_index:
                self._create_line(item, self.items[i + 1])
        self._loft_lines()

    def create_follicles_from_items(self):
        # self._follicle_shapes = []
        for item in self.items:
            follicle_name = '.'.join([item, 'follicle'])
            follicle_shape = cmds.createNode(
                'follicle', n='%sShape' % (follicle_name))
            follicle_transform = cmds.listRelatives(
                follicle_shape, p=True, typ='transform')[0]
            follicle_transform = cmds.rename(follicle_transform, follicle_name)
            cmds.connectAttr(
                '.'.join([self.ribbon_shape, 'worldMatrix[0]']),
                '.'.join([follicle_shape, 'inputWorldMatrix']), f=True)
            uv_values = get_uv_coordinates(self.ribbon_shape,
                                           cmds.xform(item, q=True, ws=True,
                                                    t=True))
            for param, val in zip('UV', uv_values):
                min_val = cmds.getAttr('{}.minValue{}'.format(
                    self.ribbon_shape, param))
                max_val = cmds.getAttr('{}.maxValue{}'.format(
                    self.ribbon_shape, param))
                val_range = max_val - min_val
                cmds.setAttr(
                    '{}.parameter{}'.format(follicle_shape, param),
                    float(val) / val_range)

            for channel in ('transl', 'rot'):
                cmds.connectAttr(
                    '{}.out{}ate'.format(follicle_shape, channel.capitalize()),
                    '{}.{}ate'.format(follicle_transform, channel), f=True)
            cmds.connectAttr(
                '.'.join([self.ribbon_shape, 'local']),
                '.'.join([follicle_shape, 'inputSurface']), force=True)
            cmds.parent(item, follicle_transform)
            # self._follicle_shapes.append(follicle_shape)
        # create_lattice_from_items(self.items[0], self.items[-1])

    def create_average_locator(self):
        for item in self.items:
            matrix = cmds.xform(ws=True, q=True, matrix=True)
