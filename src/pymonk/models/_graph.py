from qtpy.QtGui import QPixmap

from pymel.core import PyNode

from smks_core.src.logging.singletons import LOGGER
from smks_core.src.logging.utils import get_
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.background_pixmap import BackgroundGraphicsPixmapItem
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_node import GraphNode
from smks_core.src.python.object_types import check_type
from supa.lib.py_tools.base_mvc_pattern.model import BaseMVCModel
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.exceptions import UnregisteredNodeError
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.graph_edge import Edge
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.guide_graph_nodes import GuideGraphNode
from smks_core.src.pymonk.views.blocks.body.graph_views.graph_items.limb_graph_nodes import LimbNode


class PymonkGraphModel(BaseMVCModel):

    def __init__(self):
        self._edges = set()
        self._read_only = False
        self._graph_to_maya_node = {}
        self._pixmap_to_limb_model = {}
        self._landmarks = []

    @property
    def read_only(self):
        return self._read_only

    @property
    def edges(self):
        return self._edges

    # region Public Method
    def register_node(self, node: GraphNode, limb_model: MayaLimbModel):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        TODO - Use UID to register limb_model
        """
        LOGGER.info(f'Registering node: {node}...')
        LOGGER.info(f'{get_(1)}limb_model: {limb_model}')
        self._graph_to_maya_node[node] = limb_model

        # Verify that node has been correctly registered
        self._check_node(node, limb_model)
        is_registered = self.is_node_registered(node)
        LOGGER.info(f'{get_(1)}is_node_registered: {is_registered}')

    def is_node_registered(self, node: GraphNode) -> bool:
        return node in self._graph_to_maya_node

    def get_maya_node(self, graph_node: GraphNode) -> PyNode:
        try:
            return self._graph_to_maya_node[graph_node]
        except KeyError:
            raise UnregisteredNodeError(f'Unable to get maya_node from '
                                        f'graph_node {graph_node}. Please '
                                        f'register node with the '
                                        f'register_node() method.')

    def get_limb_model_from_node(self, node) -> MayaLimbModel:
        """
        Args:
            node: graph node

        Returns:
            the MayaLimbModel associated with given graph node instance in the
            self._nodes dict.
        """
        # if node is None:
        #     return None

        if isinstance(node, LimbNode):
            limb_model = self.get_maya_node(node)
        elif isinstance(node, BackgroundGraphicsPixmapItem):
            limb_model = self.get_pixmap(node)
        else:
            raise TypeError(f'Expected a node of type: {LimbNode} or '
                            f'{BackgroundGraphicsPixmapItem}, got: '
                            f'{type(node)}.')

        if limb_model is None:
            raise ValueError(f'Expected a limb_model from node {node}, got '
                               f'{limb_model}.')
        return limb_model

    def get_guide_from_node(self, node: GuideGraphNode):
        """
        Return the Maya Anim Controller associated with given graph node
        instance in self._nodes dict.
        Args:
            node: graph node.

        Returns:
            Guide transform node from graph node
        """
        # if node is None:
        #     return None
        check_type(node, GuideGraphNode, 'node')
        guide = self.get_maya_node(node)
        if guide is None:
            raise RuntimeError(f'Expected a guide from node {node}, got '
                               f'{guide}.')
        return guide

    def clear_nodes(self):
        self._graph_to_maya_node = {}

    def register_pixmap(self, pixmap_item, limb_model: MayaLimbModel):
        """
        Register a node with an associated limb_model to allow selection from
        one to another
        """
        self._pixmap_to_limb_model[pixmap_item] = limb_model

        # Verify that pixmap_item has been correctly registered
        self._check_pixmap(pixmap_item, limb_model)

    def get_pixmap(self, pixmap_item: BackgroundGraphicsPixmapItem):
        try:
            return self._pixmap_to_limb_model[pixmap_item]
        except StopIteration:
            raise UnregisteredNodeError(f'Unable to get limb_model from '
                                        f'pixmap_item {pixmap_item}. Please '
                                        f'register node with the '
                                        f'register_pixmap() method.')

    def register_edge(self, edge: Edge):
        self._edges.add(edge)
    # endregion

    # region Private Methods
    def _check_node(self, node: GraphNode, limb_model: MayaLimbModel):
        """
        check that given node is well registered in the models nodes with
        pymel_lim key.
        Args:
            node: Node (QGraphicsItem)
            limb_model: limb_model instance used for node registration

        Returns:

        Raises:
            RuntimeError: if node is False (Empty or None)
            ValueError: if registered node is not given node
        """
        if not node:
            raise RuntimeError(f'Expected a node, got {node}')
        registered_limb_model = self._graph_to_maya_node.get(node)
        if limb_model != registered_limb_model:
            raise ValueError(f'Expected limb_model {limb_model}, got '
                             f'{registered_limb_model}')

    def _check_pixmap(self, pixmap: QPixmap, limb_model: MayaLimbModel):
        """
        check that given node is well registered in the models nodes with
        pymel_lim key.
        Args:
            pixmap:
            limb_model: limb_model instance used for node registration

        Raises:
            RuntimeError: if node is False (Empty or None)
            ValueError: if registered node is not given node
        """
        if not pixmap:
            raise RuntimeError(f'Expected a pixmap, got {pixmap}')
        registered_limb_model = self._pixmap_to_limb_model.get(pixmap)
        if limb_model != registered_limb_model:
            raise ValueError(f'Expected limb_model {limb_model}, got '
                             f'{registered_limb_model}')
    # endregion
