# Standard library
from typing import Optional, List, Tuple, Dict, Type

from pymel.core.nodetypes import Transform

# Local application imports
from smks_core.src.colors.enums import PrefColor
from smks_core.src.colors.data_formats import Color
from smks_core.src.linguistics.english.tools import print_list
from smks_core.src.logging.utils import get_
from smks_core.src.logging.singletons import LOGGER

# Local Python
from smks_core.src.python.dicts import get_dict_key_from_value
from smks_core.src.python.maths.constants import SIGNS, AXES_VEC_2D
from smks_core.src.python.maths.vectors.data_formats import (Vector2)
from smks_core.src.python.object_types import check_type

# Core - Maya
from smks_core.src.maya.nodes.dag.colors.utils import extract_item_color
from smks_core.src.maya.pymel_scene import select_items

# Pymonk - Exceptions
from smks_core.src.pymonk.core.exceptions.views import (MoreThaOneLimbError,
                                                        MoreThaOneAnimError)

# Pymonk - Assets
from smks_core.src.pymonk.core.assets.asset import Asset

# Pymonk - Maya - Assets
from smks_core.src.pymonk.core.maya.maya_assets.maya_asset_tools import (
    get_maya_asset_from_root_limb_model)

# Pymonk - Maya - Limbs
from smks_core.src.pymonk.core.maya.limb_hierarchy_tools import (
    get_children_limbs)
from smks_core.src.pymonk.core.maya.limb_part_tools.guides.checks import(
    is_guide)
from smks_core.src.pymonk.core.maya.limb_tools import set_new_graph_position
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_from_model, get_parent_position)
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb import MayaLimb
from smks_core.src.pymonk.core.maya.maya_limbs.maya_limb_attribute_tools\
    import limb_is_followed
from smks_core.src.pymonk.core.maya.limbs.attributes.utils import (
    get_common_limb_settings)

# Pymonk - Maya - LimbModels
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)

# Pymonk - Graph
from smks_core.src.pymonk.core.graph_settings.enums import (LimbNodeSetting,
                                                            BadgeNodeSetting,
                                                            GridSettings)
from smks_core.src.pymonk.core.graph_settings.utils import (
    get_axis_centers, get_slots_from_centers_and_sub_parts, get_splits,
    get_dimensions_from_units, get_label_dimensions,
    get_position_from_dimensions)

# Pymonk - Models
from smks_core.src.pymonk.models._graph import PymonkGraphModel

# Pymonk - Views - GraphItems
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    background_pixmap import BackgroundGraphicsPixmapItem
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    graph_node import GraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    anim_graph_nodes import FkAnim, IkAnim, BendAnim, MicroAnim, AnimGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    badge_graph_nodes import BadgeGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    exceptions import UnregisteredNodeError
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    guide_graph_nodes import GuideGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.\
    limb_graph_nodes import LimbNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.utils\
    import (get_graph_nodes_from_guides, get_pycoeur_badge_from_sub_type,
            get_badge_type_from_sub_type)

# Pymonk - Views - Dialogs
from smks_core.src.pymonk.views.dialogs.background_scale_dialog import (
    BackgroundScaleDialog)
from smks_core.src.pymonk.views.rigging_maya_widget import RiggingMayaWidget


class _PymonkGraphViewController:
    """
    Class that:
    - enables graph interactions
    - overrides PymonkViewController methods to decorate them with the
    update_asset_display decorator.
    """

    def __init__(self, model: PymonkGraphModel, view: RiggingMayaWidget):
        self._model = model
        self._view = view

    @property
    def model(self):
        return self._model

    @property
    def view(self):
        return self._view

    # region Properties
    @property
    def selected_graph_nodes(self):
        return self.view.selected_graph_nodes

    @property
    def hovered_limb_models(self):
        """
        pymel_limbs corresponding to the graph nodes currently hovered by
        user mouse in the graph view.
        Note: if a contextMenu is cast, this property returns an empty list.
        To act on hovered_limb_models when a contextMenu is active, please
        use target_limb_models property instead.
        """
        return self.get_limb_models_from_nodes(self.hovered_graph_nodes)

    @property
    def hovered_limbs(self) -> List[MayaLimb]:
        return [get_maya_limb_from_model(_) for _ in self.hovered_limb_models]

    @property
    def hovered_fk_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, FkAnim)]

    @property
    def hovered_limb_nodes(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, LimbNode)]

    @property
    def hovered_ik_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, IkAnim)]

    @property
    def hovered_leader_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, BendAnim)]

    @property
    def hovered_follower_anims(self):
        return [node for node in self.hovered_graph_nodes if
                isinstance(node, MicroAnim)]

    @property
    def hovered_anims(self):
        # hovered_graph_nodes = self.current_model.hovered_graph_nodes
        return self.get_anim_from_nodes(self.hovered_graph_nodes)

    @property
    def hovered_limb(self):
        hovered_limbs = self.hovered_limbs
        if not hovered_limbs:
            return None
        amount = len(hovered_limbs)
        if amount > 1:
            raise MoreThaOneLimbError(f'Expected ony one hovered limb, got: '
                                      f'{amount}.')
        return hovered_limbs[0]

    @property
    def hovered_anim(self):
        hovered_anims = self.hovered_anims
        if not hovered_anims:
            return None
        amount = len(hovered_anims)
        if amount > 1:
            raise MoreThaOneAnimError(f'Expected ony one hovered anim, got: '
                                      f'{amount}.')
        return hovered_anims[0]

    @property
    def selected_fk_anim_nodes(self):
        return [node for node in self.selected_graph_nodes if
                isinstance(node, FkAnim)]

    @property
    def target_limb_models(self):
        return self.view.current_graph.model.target_limb_models

    @property
    def target_limbs(self):
        return list(map(MayaLimb, self.target_limb_models))

    @property
    def positions_to_update(self):
        return self._positions_to_update

    @property
    def hovered_graph_nodes(self):
        return self.view.hovered_graph_nodes

    @property
    def target_limb_model(self):
        """
        Get target_limb_model from models
        :return: target LimbModel.
        :rtype: LimbModel
        """
        target_limb_models = list(self.target_limb_models)

        LOGGER.info(f'target_limb_models ({len(target_limb_models)})')
        for limb_model in target_limb_models:
            LOGGER.info(f'    - {limb_model}')

        assert target_limb_models, (f'Expected a list with 1 target_limb_model'
                                    f', got {target_limb_models}.')

        amount = len(target_limb_models)
        assert amount == 1, (f'Expected a single target_limb_model, got: '
                             f'{amount}.')
        return target_limb_models[0]
    # endregion

    # region Public Methods
    def register_landmark(self, item):
        """
        Args:
            item: (QGraphicsLineItem instance)
        """
        self._landmarks.append(item)

    def set_edges_display(self, state):
        self.view.current_graph.set_edges_display(state)

    def handle_graph_selection_changed(self, nodes):
        maya_nodes = self._update_maya_selection_from_nodes(nodes)

        limb_models = self.get_limb_models_from_nodes(nodes) # TODO script job?
        guides = self.get_guides_from_nodes(nodes)  # TODO use script job?

        limbs = [get_maya_limb_from_model(_) for _ in limb_models]

        LOGGER.info('Updating selection label')
        LOGGER.info(f'limbs: {limbs}')
        LOGGER.info(f'guides: {guides}')
        LOGGER.info(f'nodes: {nodes}')
        self.view.update_selection_label(limbs, guides, maya_nodes)
        self._update_limb_settings(limbs)

        if maya_nodes:

            guides = [_ for _ in maya_nodes if is_guide(_)]
            print_list(limbs, 'limbs')
            print_list(guides, 'guides')

            if limbs and not guides:
                self._view.show_limbs_buttons()
            elif guides and not limbs:
                self._view.show_guides_buttons()
            else:
                self._view.show_asset_buttons()
        else:
            self._view.show_asset_buttons()

    def handle_graph_node_position_changed(self, graph_node: GraphNode,
                                           position: Vector2):
        if not self.model.is_node_registered(graph_node):
            # Non yet registered graph nodes are ignored to avoid re-assigning
            # the same position already stored inside the limb's attributes
            # during the limb_drawing (more cost-efficient).
            return
        limb_model = self.model.get_limb_model_from_node(graph_node)
        set_new_graph_position(limb_model, position)

    def get_selected_anims(self):
        # selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_anim_from_nodes(self.selected_graph_nodes)

    def get_selected_guides(self):
        # selected_graph_nodes = self.current_model.selected_graph_nodes
        return self.get_guides_from_nodes(self.selected_graph_nodes)

    def get_last_selected_limb_model(self):
        try:
            return self.get_selected_limb_models_from_graph()[-1]
        except IndexError:
            return None

    def add_position_to_update(self, graph_node: GraphNode,
                               position: Tuple[int, int]):
        """
        Add a tuple of PymelLimb and position based on given node and position,
        in self._positions_to_update list attribute.
        Args:
            graph_node: graph node instance
            position: 2d pixel integer position (x, y)
        """
        check_type(graph_node, (GraphNode, BackgroundGraphicsPixmapItem))
        self._positions_to_update.append((graph_node, position))

    def clear_positions_to_update(self):
        self._positions_to_update = []

    def get_node_from_limb_model(
            self, limb_model: MayaLimbModel) -> Optional[GraphNode]:
        """
        Args:
            limb_model:

        Returns:
            graph node instance associated with given limb_model in
            self._nodes dict.
        """
        LOGGER.warning('Delete later')
        raise DeprecationWarning('Please stop using this')
        return get_dict_key_from_value(self.current_model.graph_to_maya_node,
                                       limb_model)

    def set_hovered_as_target(self):
        """
        Set currently hovered limb_models as target_limb_models
        """
        hovered_limb_models = self.hovered_limb_models
        self.model.target_limb_models = set(hovered_limb_models)
        target_limb_models = self.model.target_limb_models

    def get_nodes_from_limb_models(
            self, limb_models: List[MayaLimbModel]) -> List[GraphNode]:
        return [self.get_node_from_limb_model(limb_model) for limb_model in
                limb_models]

    def get_hovered_anims(self) -> List[Transform]:
        hovered_graph_nodes = self.hovered_graph_nodes

        LOGGER.info(f'hovered_graph_nodes ({len(hovered_graph_nodes)})')
        for graph_node in hovered_graph_nodes:
            LOGGER.info(f'    - {graph_node}')

        return self.get_anim_from_nodes(hovered_graph_nodes)

    def get_anim_from_node(self, node) -> Optional[Transform]:
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        Args:
            node: GraphNode

        Returns:
            animation controller transform node.
        """
        if node is None:
            return None
        check_type(node, AnimGraphNode, 'node')

        try:
            # anim = get_dict_key_from_value(models.nodes, node)
            anim = self.graph_to_maya_node.get(node)
        except StopIteration:
            LOGGER.warning('models.nodes:')
            for key, value in self.graph_to_maya_node.items():
                LOGGER.warning(f'    - {key}: {value}')
            raise UnregisteredNodeError(f'Unable to get anim from node '
                                        f'{node}. Please register node with '
                                        f'the register_node() method.')
        if anim is None:
            raise RuntimeError(f'Expected an anim controller '
                               f'from node {node}, got {anim}.')
        return anim

    def get_anim_from_nodes(self, nodes: List) -> List[Transform]:
        """
        Retrieves the Maya Animation Controllers associated with a list of
        nodes.

        This method takes a list of nodes and returns a list of Maya Animation
        Controllers
        associated with each valid node. Nodes must be instances of
        AnimGraphNode.
        Args:
            nodes: A list of nodes for which to retrieve Animation Controllers.
                      Nodes should be instances of AnimGraphNode.

        Returns:
            A list of Maya Animation Controllers associated with the
            provided nodes.
        """
        return [self.get_anim_from_node(node) for node in nodes
                if isinstance(node, AnimGraphNode)]

    def get_guides_from_nodes(self,
                              nodes: List[GuideGraphNode]) -> List[Transform]:
        """
        Retrieves the Maya Animation Controllers associated with a list of
        nodes.

        This method takes a list of nodes and returns a list of Maya Animation
        Controllers
        associated with each valid node. Nodes must be instances of
        AnimGraphNode.
        Args:
            nodes: A list of nodes for which to retrieve Animation Controllers.
            Nodes should be instances of AnimGraphNode.

        Returns:
            list of Maya Animation Controllers associated with the provided
            nodes.
        """
        # return [self.model.get_guide_from_node(node) for node in nodes
        #         if isinstance(node, GuideGraphNode)]
        return [self.model.get_guide_from_node(node) for node in nodes if
                isinstance(node, GuideGraphNode)]

    def store_graph_position(self):
        """
        TODO - SPLIT AND REUSE
        Set the graph_position attribute of any graph_node that is declared
        in the positions_to_update list of the models.
        """
        positions_to_update = self.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.model.get_limb_model_from_node(node)
            if isinstance(node, GraphNode):
                parent_position = get_parent_position(limb_model)
                offset = position.subtract(parent_position)
                limb = get_maya_limb_from_model(limb_model)
                try:
                    limb.graph_position = (0, 0)
                    limb.graph_offset = offset
                except Exception as e:
                    LOGGER.warning(str(e))
                    continue
            elif isinstance(node, BackgroundGraphicsPixmapItem):
                asset = get_maya_asset_from_root_limb_model(limb_model)
                asset.background_pos = position
            else:
                raise TypeError(f'Expected a node of type {GraphNode} or '
                                f'{BackgroundGraphicsPixmapItem}, got: '
                                f'{type(node)}.')

            valid_types = (MayaLimbModel, Asset)
            assert isinstance(limb_model, valid_types), (
                f'Expected a {valid_types}, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')

        self.clear_positions_to_update()

    def store_graph_background_position(self):
        """
        Set the background graph_position attribute of any graph_node that is
        declared in the positions_to_update list of the models.
        """
        positions_to_update = self.positions_to_update
        for node, position in positions_to_update:
            limb_model = self.model.get_limb_model_from_node(node)
            assert isinstance(limb_model, MayaLimbModel), (
                f'Expected a MayaLimbModel, got : {limb_model} of type: ' 
                f'{type(limb_model)}.')
            asset = get_maya_asset_from_root_limb_model(limb_model)
            # limb_model.set_locked_attribute(AttributeRegistry.BACKGROUND_POS,
            #                                 (0, 0))
            asset.root.background_pos = 0, 0
        self.clear_positions_to_update()

    def fit_view(self):
        """
        Fit the view so that the entire graph is visible.
        """
        self.view.fit_view()
        # self.set_mode(self.model.current_root_limb_model_index)

    def select_guides_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        LOGGER.info(f'nodes: {nodes}')
        # selected_guides = self.get_selected_guides()
        # select_items(selected_guides)

    def select_anims_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select animation controllers based on graph_nodes currently selected in
        the view.
        """
        LOGGER.info(f'nodes: {nodes}')
        # selected_anims = self.get_selected_anims()
        # select_items(selected_anims)

    def update_asset_display(self, asset: Asset):
        """
        Update both the asset label and the graph to display the latest
        state of the asset.
        """
        self.model.clear_nodes()
        self._draw_asset(asset)

    def get_selected_limb_models_from_graph(self) -> List[MayaLimbModel]:
        selected_graph_nodes = self.view.selected_graph_nodes
        return self.get_limb_models_from_nodes(selected_graph_nodes)

    def set_background_scale(self, pixmap_item):
        limb_model = self.model.get_limb_model_from_node(pixmap_item)
        asset = get_maya_asset_from_root_limb_model(limb_model)
        background_scale_dialog = BackgroundScaleDialog(asset, pixmap_item,
                                                        self.view)
        background_scale_dialog.exec_()

    def get_limb_models_from_nodes(self, nodes):
        return [self.model.get_limb_model_from_node(node) for node in nodes if
                isinstance(node, LimbNode)]
    # endregion

    # region Private Methods
    def _update_maya_selection_from_nodes(self, nodes):
        maya_nodes = self._get_maya_nodes_from_graph_nodes(nodes)
        print_list(maya_nodes, 'maya_nodes')
        select_items(maya_nodes)
        return maya_nodes

    @staticmethod
    def _set_node_shape(node: GraphNode, unit, units, margin, corner_radius,
                        outline_style):
        node.set_pen_style(outline_style)
        dimensions = get_dimensions_from_units(unit, units)
        label_dimensions = get_label_dimensions(dimensions, margin)
        shape_position = get_position_from_dimensions(dimensions)
        label_position = get_position_from_dimensions(label_dimensions)
        node.set_corner_radius(corner_radius)
        node.set_shape_rect(*shape_position, *dimensions)
        node.set_margin(margin)
        node.set_label_rect(*label_position, *label_dimensions)
        node.set_splits(get_splits(unit, units, dimensions))

    def _draw_limb(self, limb: MayaLimb,
                   parent_node: GraphNode=None) -> LimbNode:
        """
        Args:
            limb:
            parent_node:

        Returns:

        """
        LOGGER.info(f'Drawing limb: {limb}')
        check_type(limb, MayaLimb, 'limb')
        node = self.view.draw_limb(parent=parent_node)

        # node settings
        LOGGER.info(f'setting label: {limb.unique_label.capitalize()}')
        node.set_label(limb.unique_label.capitalize())  # Capitalize label

        # node.set_fill_color(PrefColor[limb.color.upper()].value)
        LOGGER.info(f'setting fill_color: {limb.color}')
        node.set_fill_color(limb.color)

        LOGGER.info(f'setting position: {limb.graph_offset}')
        node.set_position(limb.graph_offset)

        LOGGER.info(f'setting node_shape...')
        self._set_node_shape(node, unit=LimbNodeSetting.UNIT, units=limb.units,
                             margin=LimbNodeSetting.MARGIN,
                             corner_radius=LimbNodeSetting.CORNER_RADIUS,
                             outline_style=LimbNodeSetting.OUTLINE_STYLE)

        if parent_node:
            followed = limb_is_followed(limb)
            edge = self.view.draw_relationship(parent_node, node, followed)
            self.model.edges.add(edge)

        self.model.register_node(node, limb.model)
        LOGGER.info(f'Done Drawing limb: {limb}, returning node: {node}')
        return node

    def _add_badges(self, limb: MayaLimb,
                    limb_node: LimbNode) -> List[BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            limb:
            limb_node:

        Returns:
            new badges

        """
        badge_unit = LimbNodeSetting.UNIT

        direction = limb.graph_direction
        units = limb.units
        # color = PrefColor[limb.color.upper()].value
        color = limb.color
        secondary_direction = limb.secondary_graph_direction

        x_centers = get_axis_centers(badge_unit, units, 0)
        y_centers = get_axis_centers(badge_unit, units, 1)
        slots = get_slots_from_centers_and_sub_parts(
                x_centers, y_centers, direction, secondary_direction,
                tuple(limb.sub_parts.keys()))

        badges = []
        for sub_type, slots in slots.items():
            badge_type = get_badge_type_from_sub_type(sub_type)
            label = sub_type
            for i, slot in enumerate(slots):
                badges.append(self._create_badge_node(badge_type,
                                                      limb_node,
                                                      position=slot,
                                                      color=color,
                                                      label=label))
        return badges

    def _add_guide_badges(self, limb: MayaLimb, limb_node: LimbNode) -> List:
        if not limb.guides:
            return []

        badge_unit = LimbNodeSetting.UNIT

        direction = limb.graph_direction
        guide_units = limb.guide_units
        secondary_direction = limb.secondary_graph_direction

        x_centers = get_axis_centers(badge_unit, guide_units, 0)
        y_centers = get_axis_centers(badge_unit, guide_units, 1)
        slots = get_slots_from_centers_and_sub_parts(x_centers, y_centers,
                direction, secondary_direction, limb.guide_sub_parts)
        guide_nodes_list = []
        for sub_type, slots in slots.items():
            if sub_type == 'guides':
                graph_nodes = get_graph_nodes_from_guides(limb)
                for i, (guide, guide_node_type) in enumerate(graph_nodes):
                    label = f'{sub_type}{i}'
                    color = extract_item_color(guide)
                    guide_node = self._create_badge_node(guide_node_type,
                                                         limb_node,
                                                         color=color,
                                                         position=slots[i],
                                                         label=label)
                    self.model.register_node(guide_node, guide)
                    guide_nodes_list.append(guide_node)
        return guide_nodes_list

    def add_pycoeur_badges(self, limb: MayaLimb,
                           limb_node: LimbNode) -> Dict[str, BadgeGraphNode]:
        """
        Add badges on every slot of given node.
        Args:
            limb:
            limb_node:

        Returns:
            new badges
        """
        sub_parts = limb.sub_parts

        badges = {}
        slots = get_slots_from_centers_and_sub_parts()
        for sub_type, slots in slots.items():
            anims = sub_parts.get(sub_type)
            if not anims:
                continue
            i = 0
            step = len(slots) // len(anims)

            sub_name = sub_type.upper()
            if sub_type in ('leader', ):
                sub_name = 'SUB'
            elif sub_type in ('follower', ):
                sub_name = 'SUB'

            for anim in anims:
                label = f'{sub_name}{i + 1}'
                slot = slots[step * i]
                badge_type = get_pycoeur_badge_from_sub_type(sub_type)
                color = extract_item_color(anim)
                # badge = self.view.add_badge(badge_type, parent=limb_node)
                badge = self._create_badge_node(badge_type,
                                        limb_node,
                                        color,
                                        position=slot,
                                        label=label)
                badge.setToolTip(anim.nodeName())

                # color_name = self.controller.get_item_color(anim)
                # LOGGER.info(f'color {color_name} detected from anim {anim}')

                # q_color = self.get_q_color(color_name)
                # badge.set_node_color(q_color)

                self._model.register_node(badge, anim)
                badges[sub_type] = badge
                i += 1
        return badges

    def _create_badge_node(self,
                           badge_type: Type[BadgeGraphNode],
                           limb_node: LimbNode,
                           color: Color,
                           position: Vector2,
                           label: str):

        badge = self.view.draw_badge(badge_type, parent=limb_node)

        badge.set_label(label)
        badge.set_fill_color(color)
        badge.set_position(position)

        self._set_node_shape(badge,
                             unit=BadgeNodeSetting.UNIT,
                             units=BadgeNodeSetting.UNITS,
                             margin=BadgeNodeSetting.MARGIN,
                             corner_radius=BadgeNodeSetting.CORNER_RADIUS,
                             outline_style=BadgeNodeSetting.OUTLINE_STYLE)
        return badge

    def _draw_grid_lines(self, grid_size, grid_step):
        """Draw Grid lines"""
        for i in range(grid_step, grid_size + grid_step, grid_step):
            for axis in AXES_VEC_2D:
                for direction in SIGNS:
                    value = i * direction
                    coordinates = axis.scale(value)
                    limit = axis.scale(grid_size)
                    # p1 = coordinates.subtract_vector(limit)
                    # p2 = coordinates.add_vector(limit)
                    p1 = Vector2(coordinates.x - limit.y,
                                 coordinates.y - limit.x)
                    p2 = Vector2(coordinates.x + limit.y,
                                 coordinates.y + limit.x)
                    line = self.view.draw_line(p1, p2,
                                               PrefColor.MAYA_WINDOW.value)
                    # self.model.register_landmark(line)  # scene concern

    def _draw_landmarks(self, grid_size, grid_step):
        """Draw Landmarks (perpendicular dark grey axis lines)"""
        p1_a = Vector2(-1 * grid_size, 0)
        p2_a = Vector2(grid_size, 0)
        p1_b = Vector2(0, -1 * grid_size)
        p2_b = Vector2(0, grid_size)
        for p1, p2 in ((p1_a, p2_a), (p1_b, p2_b)):
            line = self.view.draw_line(p1, p2, PrefColor.DARK_GREY.value)
            # self.register_landmark(line)

    def _draw_grid(self, grid_size: int, grid_step: int):
        grid_size *= grid_step

        # landmark_items = []

        self._draw_grid_lines(grid_size, grid_step)
        self._draw_landmarks(grid_size, grid_step)
        self.view.set_graph_minimum_size(grid_size, grid_size)

    def _recursive_draw_limb(self, limb: MayaLimb, parent_node=None):
        """
        Recursive function that goes through all children limbs in given
        limb's hierarchy.
        Args:
            limb: MayaLimb instance

        Raises:
            ValueError: if limb_model is False (Empty or None)
        """
        LOGGER.info(f'Drawing limb: {limb}')
        try:
            limb_node = self._draw_limb(limb, parent_node=parent_node)
            LOGGER.info(f'limb_node: {limb_node}')
        except Exception as e:
            LOGGER.error(str(e))

        for child in get_children_limbs(limb):
            LOGGER.info(f'child: {child}')
            try:
                self._recursive_draw_limb(child, parent_node=limb_node)
            except Exception as e:
                LOGGER.error(str(e))
                continue

        LOGGER.info(f'adding badges to limb: {limb}, limb_node: {limb_node}')
        self._add_badges(limb, limb_node) # add badges after edge for z value
        LOGGER.info(f'adding guide badges to limb: {limb}, limb_node: '
                    f'{limb_node}')
        try:
            self._add_guide_badges(limb, limb_node)
        except Exception as e:
            LOGGER.error(str(e))
        LOGGER.info(f'Done Drawing limb: {limb}')


    def _draw_optional_background(self, asset):
        """

        Args:
            asset:

        Returns:

        """
        if not asset:
            return None
        root = asset.root
        path, pos, scale = root.background_data
        if not path:
            return None
        pixmap_item = self.view.draw_background(path, pos, scale)
        self.model.register_pixmap(pixmap_item, root)
        return pixmap_item

    def _draw_asset(self, asset):
        """
        Initiates the drawing of given asset limbs starting from its
        root_limb_model.
        """
        LOGGER.info(f'drawing asset: {asset}')
        LOGGER.info(f'{get_(1)}Clearing graph...')
        self.view.clear_graph()
        # self._draw_icon()  # Deprecated Icon background

        self._draw_optional_background(asset)
        self._draw_grid(GridSettings.GRID_SIZE, GridSettings.GRID_STEP)
        if asset and asset.root:
            self.view.enable_graph()
            self._recursive_draw_limb(asset.root)

    def _update_limb_settings(self, limbs):
        """Update the view with settings based on target_limb_model"""
        # self.view.update_limb_label([str(_.model) for _ in limbs])
        active = True
        if active:
            common_settings_dict = get_common_limb_settings(limbs)
            self.view.update_limb_settings_widgets(common_settings_dict)

    def _get_maya_nodes_from_graph_nodes(self, nodes: List[GraphNode]):
        """
        Select registered maya node based on selected graph_nodes.
        """
        return [self.model.get_maya_node(node) for node in nodes
                if self.model.is_node_registered(node)]
    # endregion
