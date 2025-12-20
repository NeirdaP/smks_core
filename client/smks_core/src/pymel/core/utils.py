# Standard Libraries
import copy
import os
import sys
from pathlib import Path
from typing import Any

# Maya
from maya import cmds

# Pymel
from pymel import core as pm
from pymel.core import PyNode
from pymel.core.nodetypes import (Transform, SkinCluster, DagNode, ObjectSet,
                                  Joint)

# Core - Exceptions
from smks_core.src.exceptions import (MissingInfluencesError, HistoryError,
                                      DeprecatedDeformerDataError,
                                      NoSkinWeightsData,
                                      NoShapeError,
                                      TooManyShapesError)

# Core - Utils
from smks_core.src.smks_utils.files import (get_json_content,
                                            prepare_directory, write_json_file)
from smks_core.src.smks_utils.logging import (LOGGER, print_list, get_, SPACE,
                                              Indent)
from smks_core.src.smks_utils.maths import (get_scaled_positions, Vector3,
                                            BoundingBox3, Dimensions3)
from smks_core.src.smks_utils.python import (check_type, measure_elapsed_time,
                                             print_dict, check_types)
from smks_core.src.smks_utils.colors import PrefColor
from smks_core.src.smks_utils.linguistics import plural
from smks_core.src.smks_utils.linguistics.english.enums import SideName

# Core - Pipe
from smks_core.src.pipe import (get_best_item_file_path, CLEAN_BACKUP_GRP,
                                SKIN_DATA_EXT)


# Core - Maya
from smks_core.src.maya.core.constants import DEFAULT_SIZE
from smks_core.src.maya.core.file_utils import get_maya_path
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.display import set_items_display_type

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import (
    ShapePreset)
from ...maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.dag.constants import (
    MAYA_IDENTITY, DEFAULT_SCALE, DEFAULT_ALWAYS_DRAW_ON_TOP_STATE)
from smks_core.src.maya.naming_conventions import (MayaNamingConvention,
                                                   DEFAULT_NAMING_CONVENTION,
                                                   DefaultNames,
                                                   get_core_name_for_i_in_list)
from smks_core.src.maya.core.nodes.dag.shapes.color_utils import (get_color)
from smks_core.src.maya.core.nodes.dag.shapes.nurbs import set_shape_line_width
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.create import (
    disconnect_previous_skin_cluster, get_orig_shape_from_skin_cluster,
    connect_stored_connection_to_new_skin_cluster, delete_ghost_shape)

from smks_core.src.maya.core.nodes.create import (get_shapes_from_transform,
                                                  parent_shapes_to_transform,
                                                  check_transform_has_no_shape,
                                                  delete_tmp_transform)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.dg.deformers.get import (
    get_deformer_weights)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.config import (
    MirrorTuple)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.data.get import (
    get_skin_influences_from_xml)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.enums import (
    SurfaceAssociation, InfluenceAssociation)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.get.api import (
    get_skin_cluster_weights)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.set.api import (
    set_skin_cluster_weights)
from smks_core.src.maya.core.nodes.dg.deformers.skin_clusters.utils import (
    connect_shape_orig_to_skin_cluster, connect_skin_cluster_to_geometry,
    restore_skin_clusters, check_if_all_influences_exist,
    get_destination_items, get_copy_weights_kwargs, get_data_from_file)
from smks_core.src.maya.core.nodes.dg.deformers.weights_data import (
    DeformerData, DeformerWeightsData)
from smks_core.src.maya.core.nodes import NoSkinClusterError
from smks_core.src.maya.core.nodes.dag.shapes.utils import (get_shape_scale,
                                                            delete_item_shapes,
                                                            get_shape_color,
                                                            get_line_width)
from smks_core.src.maya.core.nodes.naming.homonyms import check_homonyms
from smks_core.src.maya.core.nodes.utils import (connect_items, set_color)
from smks_core.src.maya.core.nodes.dg.deformers.blendshape_utils import (
    get_weight_names_from_blendshape_node,
    get_blendshapes_nodes_from_item)
from smks_core.src.maya.core.nodes.export_utils import export_curve_scripts
from smks_core.src.maya.core.nodes.validator_utils import ensure_name_is_dry
from smks_core.src.maya.core.nodes.xforms.local_rotation_axes import (
    show_items_local_axes, hide_items_local_axes)

from smks_core.src.maya.core.nodes.blendshape_utils import get_scene_bs_nodes
from smks_core.src.maya.bounding_boxes import (get_shape_world_bounding_box,
                                               get_dimensions_from_b_box,
                                               get_bounding_box_center,
                                               get_max_bounding_size)
from smks_core.src.maya.create_items import create_snapped_locators
from smks_core.src.maya.core.nodes.attributes import is_connectable_attribute
from smks_core.src.maya.core.nodes.attributes.enums import (MayaAttributeType,
                                                            RotateOrder)
from smks_core.src.maya.core.nodes.naming.utils import (
    get_namespaces_from_items)
from smks_core.src.maya.core.nodes.dag.transforms.constants import MIN_RADIUS

from smks_core.src.maya.core.nodes.dag.hierarchy import (
    get_transforms_recursive, get_controller_parent, add_null)
from smks_core.src.maya.core.nodes.dag.shapes.constants import (
    DEFAULT_LINE_WIDTH)
from smks_core.src.maya.core.nodes.dag.shapes.uvs import (get_sorted_shapes_dict,
                                                          SampleSpaceEnum,
                                                          get_intermediate_states,
                                                          set_intermediate_state,
                                                          transfer_shape_uvs)
from smks_core.src.maya.rigging.constraint_switches import (
    get_nice_names, get_control_attr_name, _check_leader_items,
    _get_valid_leader_items, _check_constrained_items_scales)
from smks_core.src.maya.rigging.enums import RigModeName
from smks_core.src.maya.rigging.script_curve import get_curve_script_from_items
from smks_core.src.maya.rigging.utils import (
    get_item_scale_vector_from_scalar, joints_from_cvs, add_cancel_nulls)
from smks_core.src.maya.td.clean import export_item

# Core - Maya - Rigging
from smks_core.src.maya.rigging.constants import (DEFAULT_CONTROLLER,
                                                  DEFAULT_AIM_AXIS,
                                                  DEFAULT_TRANSFORM_TYPE,
                                                  DEFAULT_GUIDE_RADIUS,
                                                  DEFAULT_FRAME, DEFAULT_COLOR,
                                                  COLORS, COLOR_SPECIALS,
                                                  DEFAULT_UP_AXIS)

from smks_core.src.maya.selection.cmds import (
    get_controllers_from_namespaces_seq)
from smks_core.src.maya.shaders import (get_shader_connections,
                                        get_shading_group, assign_shader)
from smks_core.src.maya.naming_conventions.supamonks import SIDES


# Core - Maya - Pymel
from smks_core.src.maya.core.nodes.attributes.set.pymel import (
    show_items_joint_orient, set_items_rotate_order_for_anim)
from smks_core.src.maya.core.nodes.constraints.get.pymel import (
    get_weight_alias_list)
from smks_core.src.maya.core.nodes.constraints.tools.pymel import (
    check_constraint_types)
from smks_core.src.maya.core.nodes.attributes.get.pymel import get_in_mesh_attr


# Local Relative Imports
from .nodes.blendshape_utils import (get_static_blendshapes,
                                     delete_static_blendshapes)
from .constants import PM_SHADER_TYPES
from .nodes.dag.shapes.constants import PM_DEFORMABLE_TYPES, PM_COMPONENT_TYPES
from .constraint_utils import create_constraint
from .naming_utils import get_item_side
from .nodes.attributes.utils import add_attr, add_separator
from .nodes.dag.shapes.utils import (set_shape_nice_name, get_ring_centers,
                                     get_shape_atomic_components,
                                     get_atomic_components, scale_shapes,
                                     check_shape_has_components,
                                     set_shape_scale, set_lib_curve_direction,
                                     set_shape_color_from_list, get_shapes,
                                     get_shape)
from .nodes.dag.dag_node_utils import dag_node
from .nodes.dag.hierarchy import parent_items, parent_shape
from .nodes.dag.utils import get_related_transform
from .nodes.dag.xforms import PM_TRANSFORM_TYPES
from .nodes.dag.create import (set_shape_color, set_shape_name,
                               create_axes_locator_shape)
from .nodes.selection import (get_selected_items, select_items,
                              get_selected_curves, get_selected_joints,
                              get_selected_transforms,
                              get_selected_deformables)
from .nodes.dag.xforms.utils import get_pivots_size
from .nodes.dg.skin_clusters import (is_skin_cluster,
                                     get_serialized_skin_influences,
                                     get_shape_orig,
                                     check_skin_cluster_influences,
                                     normalize_weights,
                                     add_influences_to_skin_cluster,
                                     get_skin_cluster_config_dict,
                                     get_skin_cluster_name, can_be_deformed,
                                     get_valid_influences,
                                     check_influences_order)
from .nodes.skin_cluster_utils import get_skin_clusters, get_skin_cluster
from .nodes.utils import get_connected_make_nurb_sphere_nodes

from .virtual_instances.utils import get_pymel_item


def select_cvs():
    """Select CVs."""
    selected_items = get_selected_items()
    atomic_components = get_atomic_components(selected_items)
    select_items(atomic_components)


def export_shape_data_from_selection(destination_file_path,
                                     progress_callback) -> bool:
    """Export Shape data from selected items."""
    result = export_curve_scripts(
            items=get_selected_curves(),
            destination_file_path=destination_file_path,
            progress_callback=progress_callback)
    if result:
        return True


def import_shape_data_from_selection(source_file_path,
                                     progress_callback) -> bool:
    """Export Shape data from selected items."""
    result = import_curve_scripts(items=get_selected_curves(),
                                  source_file_path=source_file_path,
                                  progress_callback=progress_callback)
    if result:
        return True


def show_jo_on_selected_joints():
    """Display Joint Orient Attributes."""
    show_items_joint_orient(get_selected_joints(), True)


def hide_jo_on_selected_joints():
    """Hide Joint Orient Attributes."""
    show_items_joint_orient(get_selected_joints(), False)


def show_laxis_on_selected_transform():
    """Display Selected Items' Local Rotation Axes."""
    show_items_local_axes(get_selected_transforms())


def hide_laxis_on_selected_transforms():
    """Hide Selected Items' Local Rotation Axes."""
    hide_items_local_axes(get_selected_transforms())


def show_ro_on_selected_transforms():
    """
    Set Selected Items' Rotation Order attribute to Visible in the
    ChannelBox and Non-Keyable.
    """
    set_items_rotate_order_for_anim(get_selected_transforms())


def set_normal_display_on_selected_transform():
    """Set normal display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=0)


def set_template_display_on_selected_transform():
    """Set template display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=1)


def set_reference_display_on_selected_transform():
    """Set reference display."""
    set_items_display_type(get_selected_transforms(), force=True,
                           ignore_disabled=False, value=2)


@undoable
def build_curve(curve_script: dict[str, list[dict[str, Any]]],
                direction=(0, 1, 0), scale=(1, 1, 1), name=None, suffix=None):
    """Build curve."""
    assert curve_script, f"Expected a curve_script, got: {curve_script}."

    if name is None:
        name = ''

    if suffix is None:
        suffix = 'scripted#'

    root_transform = None

    for item_name, shape_dicts in curve_script.items():
        assert isinstance(shape_dicts, list), ('Expected shape_dicts list, '
                                               f'got: {shape_dicts}')

        if not shape_dicts:
            continue

        # Create Root Transform
        root_name = str(item_name)
        if name:
            root_name = str(name)

        if suffix:
            root_name = f'{root_name}_{suffix}'
        root_transform = dag_node(root_name,
                                  transform_type=MayaXform.TRANSFORM)
        for _shape_dict in shape_dicts:

            fresh_dict = copy.deepcopy(_shape_dict)

            override_dict = {}
            for attr in ('overrideEnabled',
                         'overrideColor',
                         'overrideRGBColors',
                         'overrideColorRGB',
                         'lineWidth'):
                override_dict[attr] = fresh_dict.pop(attr, None)

            # Mirror --------------------------------------------------
            if scale != (1, 1, 1):
                positions =  fresh_dict['point']
                fresh_dict['point'] = get_scaled_positions(positions, scale)
            # -------------------------------------------------------------
            transform = pm.curve(**fresh_dict)
            if name:
                transform = pm.rename(transform, name)

            if direction != (0, 0, 0):
                set_lib_curve_direction(transform, direction)

            # Parent transform's shape(s) to root_transform
            shapes = transform.getShapes()
            if shapes:
                for shape in shapes:
                    LOGGER.info(f'- shape: {shape}')
                    for attr, value in override_dict.items():
                        pm.setAttr(f'{shape}.{attr}', value)
                pm.parent(shapes, root_transform, s=True, r=True)
                pm.delete(transform)

    return root_transform


@undoable
def add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=False,
                            scale=(1, 1, 1), smart_resize=False,
                            line_width=None):
    """Add Shape To Item."""
    shapes = get_shapes(item)

    # Get previous color indexes and sizes --------------------------------
    color_indexes = []
    sizes = []
    if shapes:
        for shape in shapes:
            if not check_homonyms(f'{shape}'):
                raise RuntimeError('shape is not valid. Please check script '
                                   'editor.')

            color_index = get_shape_color(str(shape))
            if color_index not in color_indexes:
                color_indexes.append(color_index)

            if smart_resize:
                # Get shape size
                shape_components = get_shape_atomic_components(shape)
                sizes.append(get_pivots_size(shape_components))

        if replace_shape:
            pm.delete(shapes)

    if color_indexes:
        for _ in color_indexes:
            LOGGER.info(f'{get_(2)}- {_}')
    else:
        LOGGER.info('No color_indexes could be found from shapes.')

    size = DEFAULT_SIZE
    if sizes:
        size = max(sizes)
    else:
        LOGGER.debug('No sizes could be found from shapes.')
    # ---------------------------------------------------------------------

    # store line width ---------------------------------------------------
    line_widths = [shape.lineWidth.get() for shape in
                   ref_shape_item.getShapes(
                           type=MayaShapeType.NURBS_CURVE.value)]

    # Create ref_shapes ---------------------------------------------------

    ref_duplicate = pm.duplicate(ref_shape_item, rr=True, rc=True)[0]
    ref_shapes = get_shapes(ref_duplicate)
    ref_sizes = []
    for shape in ref_shapes:
        shape_components = get_shape_atomic_components(shape)
        ref_sizes.append(get_pivots_size(shape_components))

    ref_size = max(ref_sizes)

    if ref_size and size > ref_size:
        scale = get_shape_scale(size, ref_size, scale)

    # Parent ref_shapes ---------------------------------------------------
    for i, ref_shape in enumerate(ref_shapes):
        if scale != (1, 1, 1):
            set_shape_scale(ref_shape, scale)

        line_width = line_widths[i]
        ref_shape = parent_shape(ref_shape, item)
        ref_shape = set_shape_nice_name(ref_shape, item)
        if line_width is not None:
            ref_shape.lineWidth.set(line_width)

        if color_indexes:
            set_shape_color_from_list(ref_shape, i, color_indexes)

    pm.delete(ref_duplicate)


@undoable
def import_curve_scripts(items, source_file_path=None, progress_callback=None):
    """Import curve scripts."""
    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError("Given path is empty.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError("source_file_path '{}' doesn't exist.".format(
            source_file_path))

    shape_data = get_json_content(source_file_path)
    # pprint.pprint(shape_data)
    found_shape_data = 0
    for item in items:
        # item_short_name = item.split('|')[-1]
        shape_dicts = shape_data.get(item.nodeName(), None)
        LOGGER.info('shape_dicts: {}'.format(shape_dicts))
        if shape_dicts:
            found_shape_data += 1
            # shape_amount = len(shape_dicts)
            ref_shape_item = build_curve(
                curve_script={item: shape_dicts},
                direction=(0, 0, 0),
                name=item,
                suffix='import#')

            LOGGER.debug('ref_shape_item: {}'.format(ref_shape_item))
            add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=True,
                                    scale=(1, 1, 1), smart_resize=False)

            LOGGER.debug(f"Deleting ref_shape_item '{ref_shape_item}'...")
            pm.delete(ref_shape_item)
        else:
            LOGGER.debug('{}Unable to find item: {}'.format(SPACE, item))

    LOGGER.debug(
        'Found {}/{} shape data.'.format(found_shape_data, len(items)))


def get_deformers_weights(item):
    """
    Get serialized deformer weights for export and saving as json data.
    Args:
        item:

    Returns:

    """
    # deformers = get_history_deformers(item)  # TODO - DEBUG
    deformers = get_skin_clusters(item)
    deformers_weights = []
    for deformer in deformers:
        weights_data = DeformerData()
        weights_data.name = deformer.nodeName()
        weights_data.type = deformer.type()
        if is_skin_cluster(deformer):
            weights_data.influences = get_serialized_skin_influences(deformer)
            weights_data.weights = get_skin_cluster_weights(str(item),
                                                            str(deformer))
        else:
            weights_data.weights = get_deformer_weights(item, deformer)
        deformers_weights.append(weights_data.dict)
    return deformers_weights


def create_curve():
    """Create Curve."""
    get_ring_centers(c=1, j=0)


def create_joints():
    """Create Joints."""
    get_ring_centers(c=0, j=1)


def create_both():
    """Create Both."""
    get_ring_centers(c=1, j=1)


def get_geometries_from_items(items: list) -> dict:
    """

    Args:
        items:

    Returns:
        A dict of geometries associated with their corresponding components.

    """
    LOGGER.info('Getting geometries from items:')
    print_list(items, 'items')
    destination_components = get_atomic_components(items)

    destination_geos = {}
    # LOGGER.info('destination_components:')
    for component in destination_components:
        # LOGGER.info(f'{SPACE}- {component}')

        # returns the shape instead of the transform.
        # geometry_name = component.split('.')[0]

        geometry_transform = get_related_transform(component)
        geometry_name = geometry_transform.nodeName()

        if geometry_name not in destination_geos:
            destination_geos[geometry_name] = []
        destination_geos[geometry_name].append(component)
    # pprint.pprint(destination_geos)
    return destination_geos


def _import_skin_weights_from_xml_file(item, file_path, ignore_missing=False):
    """
    Function that imports skin data from a xml file onto given item.
    WARNING: Only supports a single skinCluster. For several skin clusters,
    please use the _import_skin_weights_from_json_file function.
    """
    skin_cluster = get_skin_cluster(item)
    skin_influences = get_skin_influences_from_xml(file_path)
    if not skin_cluster:
        skin_cluster = create_skin_cluster(item, skin_influences,
                                           ignore_missing=ignore_missing)
    result = import_skin(item, file_path)
    normalize_weights(item, skin_cluster)
    return result


def export_skin_through_deformer_weights_command(item, file_path,
                                             ext=SKIN_DATA_EXT):
    """
    Function to export skin data from a single skinCluster using the Maya
    deformerWeights command (Unused for now).
    Args:
        item:
        file_path:
        ext:

    Returns:

    """
    LOGGER.info(f'Exporting skin from item {item} to file_path: {file_path}.')
    if not item:
        raise RuntimeError('Cannot export skin from \'{}\'.'.format(item))
    deformers = get_skin_clusters(item)
    dirname = os.path.dirname(file_path)
    prepare_directory(dirname)
    basename = os.path.basename(file_path)
    export_path = pm.deformerWeights(basename, export=True,
                                     deformer=deformers, path=dirname)
    return export_path


def get_existing_skin_cluster(skin_cluster_name: str, item: Transform, i: int):
    assert skin_cluster_name, (f'Expected a skin_cluster_name, got: '
                               f'{skin_cluster_name}')

    skin_clusters = get_skin_clusters(item)
    try:
        skin_cluster = skin_clusters[i]
        if skin_cluster.name() != skin_cluster_name:
            pm.rename(skin_cluster, skin_cluster_name)
        return skin_cluster
    except IndexError as e:
        return None


def is_skinned(item: Transform) -> bool:
    if get_skin_clusters(item) is None:
        return False
    else:
        return True


def make_skin_cluster_unique(geometry: Transform, skin_cluster: SkinCluster):
    skin_clusters = get_skin_clusters(geometry)
    index = skin_clusters.index(skin_cluster)
    LOGGER.info(f'index: {index}')

    if len(skin_clusters) == 1:
        return skin_clusters, index
    elif skin_cluster not in skin_clusters:
        RuntimeError(f'SkinCluster: {skin_cluster} is not deforming geometry '
                     f'{geometry}')

    # skin_cluster_names = [_.nodeName() for _ in skin_clusters]
    # name_index = skin_cluster_names.index(skin_cluster.nodeName())
    # LOGGER.info(f'name_index: {name_index}')

    # if index > 0:

    shape_orig = get_shape_orig(skin_cluster, recursive=True)
    connect_shape_orig_to_skin_cluster(shape_orig, skin_cluster)
    connect_skin_cluster_to_geometry(skin_cluster, geometry)
    cmds.refresh()

    return skin_clusters, index


def create_unique_skin_cluster_duplicate(
        geometry, skin_cluster,
        surface_association: SurfaceAssociation=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple=(InfluenceAssociation.LABEL,
                                      InfluenceAssociation.ONE_TO_ONE)):
    if isinstance(skin_cluster, str):
        skin_cluster = PyNode(skin_cluster)

    skin_clusters = get_skin_clusters(geometry)
    index = skin_clusters.index(skin_cluster)
    LOGGER.info(f'index: {index}')

    skin_clusters, index = make_skin_cluster_unique(geometry, skin_cluster)

    depend_node = pm.duplicate(geometry, rr=True,
                             n=f'{geometry}_{skin_cluster}_skin_proxy_geo')[0]
    duplicate = PyNode(depend_node)
    dest_skin_cluster = create_destination_skin_cluster_from_source(
            skin_cluster, duplicate)
    copy_skin(source_geo=geometry,
              destination_geo=duplicate,
              # component_selection=[duplicate, ],
              mirror=None,
              surface_association=surface_association,
              influence_association=influence_association)

    shape_orig = get_shape_orig(skin_cluster, recursive=True)
    restore_skin_clusters(shape_orig, skin_cluster, skin_clusters,
                          index, geometry)

    LOGGER.info(f'duplicate: {duplicate}')
    return duplicate


def get_initialized_skin_cluster(skin_cluster_data: DeformerData, item, i):
    """

    Args:
        skin_cluster_data:
        item:
        i: if not 0, skinCluster will be an extra skinCluster (multiple
        nodes on a single shape)

    Returns:

    """
    skin_cluster_name = skin_cluster_data.name
    influences = skin_cluster_data.influences

    valid_influences = check_if_all_influences_exist(influences)

    skin_cluster = get_existing_skin_cluster(skin_cluster_name, item, i)
    if skin_cluster:
        try:
            check_skin_cluster_influences(skin_cluster, valid_influences)
        except MissingInfluencesError as e:
            LOGGER.error(str(e))
            add_influences_to_skin_cluster(skin_cluster, e.missing_influences)
    else:
        args = (item, valid_influences)
        kwargs = {'name': skin_cluster_name}
        if i == 0:
            skin_cluster = create_skin_cluster(*args, **kwargs)
        else:
            skin_cluster = create_extra_skin_cluster(*args, **kwargs)
    check_skin_cluster_influences(skin_cluster, valid_influences)

    if not skin_cluster:
        raise RuntimeError(f'Unable to initialize any skin cluster from '
                           f'skin_cluster_data: {skin_cluster_data}, on item: '
                           f'{item}.')
    return skin_cluster


def ensure_is_skinned(item: Transform):
    """
    Args:
        item:

    Raises:
        NoSkinClusterError: if given item is not deformed by any skinCluster
        node.
    """
    if not is_skinned(item):
        raise NoSkinClusterError(f'Item \'{item}\' is not deformed by any '
                                 f'skinCluster.')


def sort_skinned_and_non_skinned_items(items: list) -> tuple[list, list]:
    """
    Filter given items list to return only those whose shapes are directly
    deformed by a skinCluster node.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned_items = []
    non_skinned_items = []
    LOGGER.info(f'items: {items}')
    for item in items:
        if is_skinned(item):
            skinned_items.append(item)
        else:
            non_skinned_items.append(item)

    LOGGER.info(f'skinned_items: {skinned_items}')
    LOGGER.info(f'non_skinned_items: {non_skinned_items}')
    return skinned_items, non_skinned_items


def get_source_skin_cluster(geometry) -> SkinCluster:
    """

    Args:
        geometry:

    Returns:
        skinCluster node affecting given geometry.

    Raises:
        NoSkinClusterError: if no skinCluster node affects the geometry.
    """
    LOGGER.info(f'geometry: {geometry}')
    shapes = cmds.listRelatives(str(geometry), c=True, s=True,
                                noIntermediate=True)
    LOGGER.info(f'shapes: {shapes}')


    source_skin_cluster = get_skin_cluster(geometry)
    LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
    if not source_skin_cluster:
        raise NoSkinClusterError('Expected a skinned source geometry, '
                                 f'got: {geometry}, deformed by: '
                                 f'{source_skin_cluster}.')
    return source_skin_cluster


def create_skin_cluster_and_set_weights(skin_cluster_data: DeformerData,
                                        item,
                                        i: int):
    skin_cluster = get_initialized_skin_cluster(skin_cluster_data, item, i)

    influences = skin_cluster_data.influences
    weights_dict = skin_cluster_data.weights
    pm.refresh()

    set_skin_cluster_weights(item.name(), skin_cluster.name(), influences,
                             weights_dict)


@undoable
def copy_skin(
        source_geo: Transform,
        destination_geo: Transform,
        component_selection: list=None,
        mirror: MirrorTuple=None,
        surface_association: SurfaceAssociation=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple=(InfluenceAssociation.LABEL,
                                      InfluenceAssociation.ONE_TO_ONE)):
    """
    Copy Skin from source geometry to destination geometry.
    Args:
        source_geo: Source geometry.
        destination_geo: Destination Geometry.
        component_selection: optional destination geometry components to
        copy skin weights onto.
        mirror: Tuple or List of (search, replace) strings
        surface_association: The surfaceAssociation flag controls how the
        weights are transferred between the surfaces: "closestPoint",
        "rayCast", or "closestComponent". The default is closestComponent.
        influence_association: The influenceAssociation flag controls how
        the influences on the source and target skins are matched up. The
        flag can be included multiple times to specify multiple association
        schemes that will be invoked one after the other until all
        influences have been matched up. Supported values are
        "closestJoint", "closestBone", "label", "name", "oneToOne". The
        default is closestJoint.
    """
    if not source_geo:
        raise ValueError(f'Expected a source_geo, got: {source_geo}')

    if not destination_geo:
        raise ValueError(f'Expected a destination_geo, got: {destination_geo}')
    LOGGER.info('Copying skin weights')
    LOGGER.info(f'{get_(1)}From: {source_geo=}')
    LOGGER.info(f'{get_(1)}To: {destination_geo=}')
    LOGGER.info(f'{get_(1)}Optional: {component_selection=}')

    destination_items, stored_selection = get_destination_items(
            destination_geo, component_selection)

    kwargs = get_copy_weights_kwargs(surface_association,
                                     influence_association, mirror)
    LOGGER.info(f'{source_geo=}')
    LOGGER.info(f'{destination_items=}')
    LOGGER.info(f'{kwargs=}')

    source_skin_cluster = get_skin_cluster(source_geo)
    destination_skin_cluster = get_skin_cluster(destination_geo)
    LOGGER.info(f'source_skin_cluster: {source_skin_cluster}')
    LOGGER.info(f'destination_skin_cluster: {destination_skin_cluster}')

    if destination_skin_cluster is None:
        destination_skin_cluster = create_destination_skin_cluster_from_source(
                source_skin_cluster, destination_geo)
    source_geo_name = str(source_geo)

    if destination_items:
        if isinstance(destination_items, (list, tuple)):
            destination_item_names = [str(_) for _ in destination_items]
        else:
            destination_item_names = destination_items
        LOGGER.info(f'{destination_item_names=}')
        args = cmds.ls(source_geo_name, destination_item_names)
    else:
        destination_geo_name = str(destination_geo)
        args = cmds.ls(source_geo_name, destination_geo_name)
        kwargs['ss'] = str(source_skin_cluster)
        kwargs['ds'] = str(destination_skin_cluster)

    LOGGER.info(f"""cmds.copySkinWeights(*{args},  **{kwargs})""")
    cmds.copySkinWeights(*args, **kwargs)
    if stored_selection:
        LOGGER.info(f'{get_(2)}Re-selecting stored selection...')
        cmds.select(stored_selection, replace=True)


def import_skin(item: object, file_path: str, ext: str=SKIN_DATA_EXT,
                remap: bool=None):
    """
    Import skin weights from given file_path with given file extension, on
    given item.
    Args:
        item: item deformed by a skinCluster
        file_path: file_path to the skin data
        ext: skin data file extension
        remap: state of the remap feature (default is None)

    Returns:

    """
    skin_cluster = get_skin_cluster(item)
    if not skin_cluster:
        raise HistoryError('Given item has no skinCluster input.')

    dirname = os.path.dirname(file_path)
    dirname = get_maya_path(dirname)

    basename = os.path.basename(file_path)

    method = 'index'
    result = pm.deformerWeights(basename,
                                im=True,
                                deformer=skin_cluster,
                                format=ext.upper(),
                                method=method,
                                remap=remap,
                                path=dirname)
    normalize_weights(item, skin_cluster)
    return result


def prune_skin_weights(curve, value=0.1):
    source_skin_cluster = get_skin_cluster(curve)
    pm.skinPercent(source_skin_cluster, curve, pruneWeights=value)


def get_only_skinned_items(items) -> list:
    """
    Filter given items list to return only those who's shapes are directly
    deformed by a skinCluster node.
    Args:
        items: input items list.

    Returns:
        list of items deformed by a skinCluster.
    """
    skinned, non_skinned = sort_skinned_and_non_skinned_items(items)
    return skinned


def import_skin_weights_from_file(item: Transform, file_path: Path,
                                  remap_dict: dict=None):
    """
    Import skin weights on given item
    Args:
        item:
        file_path:
        remap_dict:

    Returns:

    """
    if not item:
        raise ValueError(f'Expected item, got: {item}.')
    # skin_clusters = get_skin_clusters(item)
    # if not skin_clusters:
    #     raise HistoryError('Given item has no skinCluster input.')

    if remap_dict:
        print_dict(remap_dict, 'remap_dict')
        check_type(remap_dict, dict, 'remap_dict')

    deformers_data_list = get_data_from_file(file_path)
    if not deformers_data_list:
        return False

    for i, raw_skin_cluster_data_dict in enumerate(deformers_data_list):
        skin_cluster_data = DeformerData(raw_skin_cluster_data_dict)
        try:
            if remap_dict:
                skin_cluster_data.remap_influences(remap_dict)

            create_skin_cluster_and_set_weights(skin_cluster_data, item, i)

        except DeprecatedDeformerDataError as e:
            DeprecatedDeformerDataError(f'{e}\nPlease re-export DeformerData '
                                        f'for item: {item}')
    return True


@measure_elapsed_time
def set_skin_cluster_weights_pymel(item: object, influences: list,
                                   vertices_weights: list,
                                   skin_cluster: object):
    """

    Args:
        item (pm.nt.Transform): item that the skinCluster deforms
        influences (list):
        vertices_weights (list): list of vertices weights (based on
        influences indices)
        tuples.
        skin_cluster (pm.nt.SkinCluster):

    Returns:

    """
    def get_status(progress):
        return (f'Setting skin weights\nitem: {item}\nskinCluster: '
                f'{skin_cluster}\nvertex: {progress}')

    cmds.progressWindow(title=f'Setting Skin Cluster Weights...',
                      progress=0, status=get_status(0),
                      maxValue=len(vertices_weights), isInterruptable=False)
    item = get_pymel_item(item)
    shape = item.getShape(noIntermediate=True)
    for v, vertex_weights in enumerate(vertices_weights):
        if not vertex_weights:
            continue
        cmds.progressWindow(edit=True, progress=v, status=get_status(v))
        assert v >= 0,f'Expected vertex index, got: {v}'
        vertex = shape.vtx[v]
        transform_values = [(i, w) for w, i in zip(vertex_weights, influences)]
        pm.skinPercent(skin_cluster, vertex, transformValue=transform_values)
    normalize_weights(item, skin_cluster)
    cmds.progressWindow(endProgress=True)


def create_controller(
        core_name=DefaultNames.CONTROLLER,
        rig_dag_type: RigDagType=RigDagType.CONTROLLER,
        matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale: Vector3=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        line_width: float=-1,
        rotate_order: RotateOrder=RotateOrder.XYZ,
        transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE,
        always_on_top: bool=DEFAULT_ALWAYS_DRAW_ON_TOP_STATE,
        dry: bool=False) -> DagNode | list[str]:
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    dag_node_result = dag_node(name=name,
                               rig_dag_type=rig_dag_type,
                               parent=parent,
                               matrix=matrix,
                               scale=scale,
                               shape_direction=shape_direction,
                               shape_preset=shape_preset,
                               transform_type=transform_type,
                               line_width=line_width,
                               rotate_order=rotate_order,
                               always_on_top=always_on_top,
                               dry=dry)
    if dry:
        assert isinstance(dag_node_result, list)
        for node in dag_node_result:
            assert isinstance(node, str)
        return dag_node_result
    else:
        assert  isinstance(dag_node_result, DagNode)
        return dag_node_result


def create_destination_skin_cluster_from_source(source: SkinCluster,
                                                destination: Transform):
    """
    Create a new skinCluster on destination geometry, based on given source
    skinCluster's parameters. A name, based on destination geometry's
    shortName, is automatically defined for the new skinCluster.
    Args:
        source: source skinCluster node.
        destination: destination geometry transform.

    Returns:
        Newly created skinCluster instance
    """
    skin_cluster_config_dict = get_skin_cluster_config_dict(source,
                                                            mirror=None)
    skin_cluster_config_dict[DeformerWeightsData.TYPE] = pm.objectType(source)
    skin_cluster_name = get_skin_cluster_name(destination)
    skin_cluster_config_dict[DeformerWeightsData.NAME] = skin_cluster_name

    skin_cluster_data = DeformerData(skin_cluster_config_dict)
    skin_cluster = get_initialized_skin_cluster(skin_cluster_data,
                                               destination, i=0)
    return skin_cluster


def create_sys_controller(
        core_name='new_sys_controller#',
        rig_dag_type: RigDagType=RigDagType.SYS_CONTROLLER,
        matrix=MAYA_IDENTITY,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale=DEFAULT_SCALE,
        shape_direction=DEFAULT_AIM_AXIS,
        shape_preset: ShapePreset=DEFAULT_CONTROLLER,
        line_width:float=-1,
        rotate_order: RotateOrder=RotateOrder.XYZ,
        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type, line_width=line_width,
                    rotate_order=rotate_order)


def create_preset_curve(core_name='new_preset_curve#',
                        rig_dag_type: RigDagType=RigDagType.NURBS_CURVE,
                        matrix=MAYA_IDENTITY,
                        naming_convention=DEFAULT_NAMING_CONVENTION,
                        parent=None, side=None, extra_part='',
                        scale=DEFAULT_SCALE,
                        shape_direction=DEFAULT_AIM_AXIS,
                        shape_preset=DEFAULT_CONTROLLER,
                        transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type)


def create_transform_deprecated(core_name=DefaultNames.TRANSFORM,
                     rig_dag_type: RigDagType=RigDagType.TRANSFORM,
                     matrix=None,
                     naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                     side=None, scale=None):
    """
    UNUSED? TODO - DELETE?
    Return a new joint item with a suffix _skin
    """
    name = naming_convention.get_name(core_name, rig_dag_type, side=side)
    return dag_node(name=name, rig_dag_type=rig_dag_type, matrix=matrix,
                    parent=parent, scale=scale)


def create_group(core_name: str,
                 rig_dag_type: RigDagType=RigDagType.GROUP,
                 matrix=MAYA_IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION,
                 extra_part=None,
                 parent=None,
                 side=None,
                 scale=DEFAULT_SCALE):
    """
    Return a new joint item with a suffix _skin
    """
    if core_name is None:
        core_name = DefaultNames.GROUP
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, matrix=matrix,
                    parent=parent, scale=scale)


@undoable
def preset_curves(core_names: list, matrices: list=None,
                  naming_convention=DEFAULT_NAMING_CONVENTION,
                  parents: list = None, side=None, scale=DEFAULT_SCALE,
                  shape_direction: list=DEFAULT_AIM_AXIS,
                  shape_preset: ShapePreset=DEFAULT_CONTROLLER,
                  transform_type: MayaXform=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new nurbsCurve item
    """
    valid_core_names_types = (list, tuple)
    if not isinstance(core_names, valid_core_names_types):
        raise TypeError(f'Expected core_names of type '
                        f'{valid_core_names_types}, got {type(core_names)}.')

    transforms = []
    if matrices:
        # Creating new transforms with shapes at specified locations (matrices)
        LOGGER.info(f'Using provided {len(matrices)} matrices...')

        if matrices and not transform_type:
            raise ValueError(f'Expected a transform_type with matrices, '
                             f'got {transform_type}.')

        # Looping on matrices
        for i, matrix in enumerate(matrices):
            core_name = get_core_name_for_i_in_list(i, core_names)
            new_transform = create_preset_curve(
                    core_name=core_name, matrix=matrix,
                    naming_convention=naming_convention, parent=None,
                    side=side, scale=scale, shape_direction=shape_direction,
                    shape_preset=shape_preset,
                    transform_type=DEFAULT_TRANSFORM_TYPE)
            transforms.append(new_transform)
    else:
        if transform_type is None:
            transform_type = DEFAULT_TRANSFORM_TYPE
        if parents:
            # Creating new transforms and shapes
            # Looping on parents
            for i, parent in enumerate(parents):
                core_name = get_core_name_for_i_in_list(i, core_names)
                new_transform = create_preset_curve(
                        core_name=core_name, matrix=MAYA_IDENTITY,
                        naming_convention=naming_convention, parent=parent,
                        side=side, scale=scale,
                        shape_direction=shape_direction,
                        shape_preset=shape_preset,
                        transform_type=transform_type)
                transforms.append(new_transform)
        else:
            LOGGER.warning(f'parents: {parents}')
            if core_names:
                for i, core_name in enumerate(core_names):
                    new_transform = create_preset_curve(
                            core_name=core_name,
                            matrix=MAYA_IDENTITY,
                            naming_convention=naming_convention,
                            parent=parent,
                            side=side, scale=scale,
                            shape_direction=shape_direction,
                            shape_preset=shape_preset,
                            transform_type=transform_type)
                    transforms.append(new_transform)
            else:
                raise RuntimeError('Unexpected transform creation mode')
    if not transforms:
        raise RuntimeError('No transform created.')
    return transforms


def add_nurbs_curve_shape_to_item(
        item: Transform,
        naming_convention=DEFAULT_NAMING_CONVENTION,
        scale=DEFAULT_SCALE,
        shape_direction= DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_CONTROLLER,
        replace: bool=False):
    LOGGER.info(f'item: {item}')
    # new_curve_transforms = preset_curves(core_names=[], matrices=[],
    #                                      naming_convention=naming_convention,
    #                                      parents=items, side=None, scale=scale,
    #                                      shape_direction=shape_direction,
    #                                      shape_preset=shape_preset,
    #                                      transform_type=None)
    new_curve_transform = create_preset_curve(
            naming_convention=naming_convention,
            scale=scale,
            shape_direction=shape_direction,
            shape_preset=shape_preset)
    new_curve_transform_name = f'{new_curve_transform}'
    LOGGER.info(f'new_curve_transform: {new_curve_transform_name}')

    color = get_color(item)
    LOGGER.info(f'color: {color}')
    if isinstance(color, (list, tuple)):  # assume item has one color.
        raise NotImplementedError('Please implement multi shapes feature.')

    try:
        line_width = get_line_width(item)
    except ValueError as e:
        LOGGER.warning(f'Unable to get lineWidth from {item=}: {e}')
        line_width = -1

    if replace:
        delete_item_shapes(item)

    shapes = get_shapes_from_transform(new_curve_transform_name)
    parent_shapes_to_transform(shapes, f'{item}')
    for i, shape in enumerate(shapes):
        set_shape_color(shape, color)
        set_shape_line_width(shape, line_width)
        set_shape_name(shape, f'{item.nodeName()}{i + 1}Shape')

    check_transform_has_no_shape(new_curve_transform_name)
    delete_tmp_transform(new_curve_transform_name)


@undoable
def update_with_nurbs(items, replace=False,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
                      shape_preset=DEFAULT_CONTROLLER):
    check_type(items, list, 'items')

    for item in items:
        add_nurbs_curve_shape_to_item(item,
                                      naming_convention=naming_convention,
                                      scale=scale,
                                      shape_direction=shape_direction,
                                      shape_preset=shape_preset,
                                      replace=replace)


    LOGGER.debug(f'{SPACE}updated {len(items)} items.')
    LOGGER.debug(f'{SPACE}results: {items}')
    return items


@undoable
def create_skin_cluster(item: pm.nt.Transform,
                        joints: list,
                        name: str=None,
                        ignore_missing: bool=False,
                        extra_part: str='',
                        **kwargs) -> SkinCluster:
    """
    Create a new skinCluster node with given joints as influences.
    Args:
        item: transform of a deformable shaped item (Mesh, NurbsCurve,
        Lattice, etc...).
        joints: influences for the new skinCluster
        name: optional name of the new skinCluster node. If empty,
        an automatic name will be defined from item's name.
        ignore_missing: False to raise an error when an influence is
        missing, True, to create the skinCluster without missing_influences
        (may cause inaccurate result).
        extra_part: optional name extra_part.
        **kwargs: optional keyword arguments to be passed down to the
        skinCluster command.

    Returns:
        newly created skinCluster node.

    Raises:
        MissingInfluenceError: if some of the given joints names do not exist
        or are not unique.
    """
    item = get_pymel_item(item)

    can_be_deformed(item)

    influences = get_valid_influences(joints, ignore_missing=ignore_missing)

    name = name if name else get_skin_cluster_name(item, extra_part)

    pm.select(clear=True)
    if not influences.valid:
        raise MissingInfluencesError(influences.missing)

    valid_influences = influences.valid
    inf_names = [f'{_}' for _ in valid_influences]
    skin_cluster = pm.skinCluster(valid_influences, item, tsb=True, name=name,
                                  removeUnusedInfluence=False, **kwargs)

    check_influences_order(skin_cluster, joints)
    check_influences_order(skin_cluster, valid_influences)

    # TODO - Remove later
    check_skin_cluster_influences(skin_cluster, influences.valid)

    if influences.ignored:
        LOGGER.warning(f'{len(influences.ignored)}/{len(joints)} missing '
                       f'influences have been ignored when creating '
                       f'{skin_cluster}.')
    return skin_cluster


def create_extra_skin_cluster(*args, **kwargs):
    """
    - Store existing connection into the given item shape's inMesh attribute
    - disconnect it to allow the creation of a new skinCluster without Maya
    issuing an error
    - reconnect this existing connection to the new
    shapeOrig's inMesh attribute to allow multiple skinCluster deformations
    on a single Mesh.
    Args:
        *args:
        **kwargs:

    Returns:

    """
    item_name = args[0]
    assert item_name, f'Expected an item_name, got: {item_name}.'
    item = get_pymel_deformable(item_name)

    stored_connection = disconnect_previous_skin_cluster(item)

    kwargs['extra_part'] = '_extra'
    extra_skin_cluster = create_skin_cluster(*args, **kwargs)

    orig_shape = get_orig_shape_from_skin_cluster(extra_skin_cluster)
    connect_stored_connection_to_new_skin_cluster(stored_connection,
                                                  extra_skin_cluster)
    delete_ghost_shape(orig_shape)

    return extra_skin_cluster


def add_skin_cluster_to_geometry(geometry, joints):
    LOGGER.info(f'Adding skin cluster to geometry: {geometry}')
    try:
        create_skin_cluster(geometry, joints)
    except RuntimeError as e:
        LOGGER.warning(str(e))
        create_extra_skin_cluster(geometry, joints)


def set_shapes_scale_on_selected_items(scale: Vector3):
    selected_items = get_selected_items()
    for item in selected_items:
        scale_shapes(item, scale=scale)
    select_items(selected_items)


def copy_skin_from_proxy_to_selected(source_skin_proxy,
                                     mirror: MirrorTuple = None):
    destination_geometries = get_selected_deformables()
    copy_skin_from_proxy(source_skin_proxy, destination_geometries,
                         mirror=mirror)


def copy_skin_from_proxy(
        source_skin_proxy, destination_geometries,
        surface_association=SurfaceAssociation.CLOSEST_POINT,
        influence_association: tuple = (InfluenceAssociation.LABEL,
                                        InfluenceAssociation.ONE_TO_ONE),
        mirror: MirrorTuple = None):
    check_type(source_skin_proxy, Transform, 'source_skin_proxy')

    for destination_geo in destination_geometries:
        LOGGER.info(f'Copying skin weights from {source_skin_proxy} to '
                    f'{destination_geo}...')
        copy_skin(source_geo=source_skin_proxy,
                  destination_geo=destination_geo, mirror=mirror,
                  surface_association=surface_association,
                  influence_association=influence_association)


def import_skin_weights_on_item(skin_data_directory: Path, item: Transform,
                                ext: str, remap_dict=None):
    file_path = get_best_item_file_path(skin_data_directory, item, ext,
                                        increment_state=False)
    import_skin_weights_from_file(item, file_path, remap_dict=remap_dict)


def export_skin_weights_to_file(item: Transform, file_path: Path) -> Path:
    """
    Export skin data as a json_file.
    Note: Supports several skinClusters on a single mesh.
    Args:
        item:
        file_path:

    Returns:
        File path to the exported skin weights data, or None if no skinCluster.

    Raises:
        NoSkinClusterError: if item is not deformed by any skinCluster.
        NoSkinWeightsData: if no skinWeights data could be found from item.

    """
    skin_clusters = get_skin_clusters(item)
    if not skin_clusters:
        raise NoSkinClusterError(f'Item: {item} is not deformed by any '
                                 f'skinCluster.')

    # for skin_cluster in skin_clusters:
    #     optimize_skin_cluster_weights_export_data(skin_cluster)

    weights_data = get_deformers_weights(item)
    if not weights_data:
        raise NoSkinWeightsData(f'No weights_data could be found from item '
                                f'{item}.')
    head, tail = os.path.split(file_path)
    prepare_directory(head)
    write_json_file(weights_data, file_path)

    return Path(file_path)


def export_skin_weights_from_item(skin_data_directory, item,
                                  file_suffix, ext,
                                  i: int,
                                  max_value:int,
                                  incremental_export: bool=True):

    LOGGER.info(f'incremental_export: {incremental_export}...')
    file_path = get_best_item_file_path(skin_data_directory, item, ext,
            increment_state=incremental_export, file_suffix=file_suffix)
    LOGGER.info(f'file_path: {file_path}...')

    def get_status(item, progress, max_value, file_path):
        return (f'Exporting skin weights\n'
                f'item {progress}/{max_value}: {item}\n'
                f'file_path: {file_path}')

    pm.progressWindow(edit=True, progress=i,
                      status=get_status(item, i, max_value, file_path))
    return export_skin_weights_to_file(item, file_path)


def add_geometries_to_all_skin_set(geometries: list[Transform],
                                   all_skin_set: ObjectSet):
    for geometry in geometries:
        all_skin_set.add(geometry)


def select_controllers(
        pattern='all', anim_suffix='*_anim', facial_namespace='facial'):
    """
    Select Controllers.

    Select all maya items by name, following this pattern example:
    'Character_id0:*_anim'
    'Character_id0:facial:*_anim'.
    """
    # Get namespace_seqs
    LOGGER.debug('Getting namespace_seqs from selection...')
    namespace_seqs = get_namespaces_from_items(get_selected_items())
    LOGGER.debug('namespace_seqs: {}'.format(namespace_seqs))
    for ns_seq in namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))
    if not namespace_seqs:
        LOGGER.warning('No namespace found from selection.')

    # Add Optionnal Facial Namespace
    LOGGER.debug('Adding facial_namespace if necessary...')
    body_namespace_seqs = []
    facial_namespace_seqs = []
    if pattern in ('all', facial_namespace):
        for ns_seq in namespace_seqs:
            LOGGER.debug('{} - {}'.format(SPACE, ns_seq))
            if ns_seq:
                if facial_namespace not in ns_seq:
                    body_namespace_seqs.append(ns_seq)
                    new_seq = list(ns_seq)
                    new_seq.append(facial_namespace)
                    facial_namespace_seqs.append(new_seq)
                else:
                    facial_namespace_seqs.append(ns_seq)
    LOGGER.debug('body_namespace_seqs: {}'.format(body_namespace_seqs))
    for ns_seq in body_namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))

    LOGGER.debug('facial_namespace_seqs: {}'.format(facial_namespace_seqs))
    for ns_seq in facial_namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))

    # Get controllers from namespace sequences
    assets = []
    body_controllers = []
    for body_namespace_seq in body_namespace_seqs:
        LOGGER.debug('body_namespace_seq: {}'.format(body_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            body_namespace_seq, anim_suffix)
        assets.append(':'.join(body_namespace_seq))
        if controllers:
            body_controllers.extend(controllers)
    LOGGER.debug('body_controllers ({}):'.format(len(body_controllers)))
    for controller in body_controllers:
        LOGGER.debug('{} - {}'.format(SPACE, controller))

    facial_controllers = []
    for facial_namespace_seq in facial_namespace_seqs:
        LOGGER.debug('facial_namespace_seq: {}'.format(facial_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            facial_namespace_seq, anim_suffix)
        if controllers:
            facial_controllers.extend(controllers)
    LOGGER.debug('facial_controllers ({}):'.format(len(facial_controllers)))
    for controller in facial_controllers:
        LOGGER.debug('{} - {}'.format(SPACE, controller))

    # Get Controllers to select -----------------------------------------------
    controllers = []
    if pattern == 'all':
        controllers = body_controllers + facial_controllers
    elif pattern == 'facial':
        controllers = facial_controllers
    elif pattern == 'body':
        controllers = body_controllers
    LOGGER.debug('controllers: {}'.format(controllers))

    cmds.select(controllers, r=True)
    selected = cmds.ls(sl=True)

    sel_amount = len(selected)
    ctrl_amount = len(controllers)
    assets_amount = len(assets)

    plural = False
    if sel_amount > 1:
        plural = True

    assets_plural = False
    if assets_amount > 1:
        assets_plural = True

    if sel_amount != ctrl_amount:
        _plural = 's' * plural
        LOGGER.warning(f"Selected only {sel_amount}/{ctrl_amount} found "
                       f"controller{_plural} '{assets}'.")
    else:
        LOGGER.debug(
            "Selected {} controller{} from {} asset{}: {}.".format(
                sel_amount,
                's' * plural,
                assets_amount,
                's' * assets_plural,
                assets))


def get_pymel_deformable(input_arg) -> Transform | Joint:
    """
    Get a pymel instance from input_arg (is not already one) and check if its
    shapes are of any deformable type. If so, return the pymel instance.
    Args:
        input_arg (str, pm.Transform, pm.Joint): str name or pymel
        instance of a transform node with at least one deformable shape.

    Returns (pm.Transform, pm.Joint):
        transform or joint node (depending on input_arg) with at least one
        deformable shape child.

    Raises:
        TypeError: if given input_arg has no deformable shape child.
    """
    item = get_pymel_item(input_arg)
    for shape in item.getShapes():
        if isinstance(shape, PM_DEFORMABLE_TYPES):
            return item
    raise TypeError(f'Expected a deformable item of type '
                    f'{PM_DEFORMABLE_TYPES}, got: {item} of type: '
                    f'{type(item)}.')


def is_mesh__connectable(source_msh) -> bool:
    """
    Return True if dest_msh has no incoming connection in his shape's inMesh
    attribute and False otherwise
    Raise an Error if dest_msh has more than one shape
    """
    source_shape = get_shape(source_msh)
    return is_connectable_attribute(get_in_mesh_attr(source_shape))


def get_item_blendshapes(item):
    bs_nodes = get_blendshapes_nodes_from_item(item)
    blendshapes = []
    for bs_node in bs_nodes:
        blendshapes += get_weight_names_from_blendshape_node(bs_node)
    return blendshapes


def get_all_static_blendshapes(create_set=True, indent=0):
    bs_nodes = get_scene_bs_nodes(indent=indent)
    static_blendshapes = []
    for bs_node in bs_nodes:
        static_blendshapes += get_static_blendshapes(
            bs_node, indent=(indent + 1))
    for bs in static_blendshapes:
        LOGGER.debug('{}- {}'.format(SPACE * (indent + 1), bs))
    if create_set:
        cmds.sets(static_blendshapes, n='static_blendshapes_set')
    return static_blendshapes


def delete_all_static_blendshapes(indent=0):
    bs_nodes = get_scene_bs_nodes(indent=indent)
    for bs_node in bs_nodes:
        delete_static_blendshapes(bs_node)


def get_assigned_shaders(shape):
    shaders = []
    for src, dest in get_shader_connections(shape):
        connections = pm.listConnections(dest, p=False, c=True)
        for sub_src, sub_dest in connections:
            if type(sub_src) in PM_SHADER_TYPES:
                shaders.append(sub_src)

            if type(sub_dest) in PM_SHADER_TYPES:
                shaders.append(sub_dest)
    return shaders


def unassign_shader(shape, shader=None):
    """
    Un-assign shader
    Args:
        shape:
        shader:

    """
    if not shader:
        shader = get_assigned_shaders(shape)
        LOGGER.info('shader: {}'.format(shader))
    if not shader:
        raise RuntimeError(
            'No shader seems to be assigned to shape:\n{}{}'.format(
                SPACE, shape))
    shading_group = get_shading_group(shader)
    LOGGER.info('shading_group: {}'.format(shading_group))

    shape = str(shape)
    shading_group = str(shading_group)
    LOGGER.info('unassigning shape from shading_group...'.format())
    LOGGER.info('{}shape: {}({})'.format(SPACE, shading_group, type(shape)))
    LOGGER.info('{}shading group: {} ({})'.format(
        SPACE, shading_group, type(shading_group)))
    LOGGER.info("maya.cmds.sets('{}', rm='{}')".format(
        str(shape), str(shading_group)))
    cmds.sets(shape, rm=str(shading_group))


def get_selected_components_of_shape_type(typ: str,
                                          ordered_selection=False) -> list:
    selected_items = get_selected_items(ordered_selection=ordered_selection,
                                        typ=typ)
    components = []
    for item in selected_items:
        if type(item) in PM_COMPONENT_TYPES:
            components.append(item)
    return list(components)


def _create_guide_transform(
        core_name='new_guide_node#',
        rig_dag_type: RigDagType=RigDagType.EYE_GUIDE,
        matrix: list[float]=MAYA_IDENTITY,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str=None,
        scale=DEFAULT_SCALE,
        shape_preset=ShapePreset.SPHERE,
        shape_direction=DEFAULT_AIM_AXIS,
        dry: bool = False) -> Transform | list[str]:
    dry_names = []
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=RigDagType.GUIDE, side=side,
                                      extra_part=extra_part)
    ensure_name_is_dry(name, dry)
    dag_node_result = dag_node(name=name,
                               rig_dag_type=rig_dag_type,
                               parent=parent,
                               matrix=matrix,
                               scale=scale,
                               shape_preset=shape_preset,
                               shape_direction=shape_direction,
                               dry=dry)
    if dry:
        assert isinstance(dag_node_result, list)
        guide = dag_node_result[0]
        dry_names.append(guide)
    else:
        assert isinstance(dag_node_result, (Transform, Joint))
        guide = dag_node_result
        assert isinstance(guide, Transform)

    locator_shapes = create_axes_locator_shape(guide, dry=dry)
    if dry:
        dry_names.extend(locator_shapes)  # store shape names in dry mode.

    LOGGER.info(f'{dry_names=}')

    if not dry:
        # Create leader radius attribute
        radius_attr = add_attr(guide,
                               MayaAttributeType.DOUBLE,
                               'radius',
                               min_value=MIN_RADIUS,
                               dv=DEFAULT_GUIDE_RADIUS)

        radius_attr_str = str(radius_attr)
        # Connect new leader radius attribute in the shapes size attributes
        for _shape in guide.getShapes():
            LOGGER.info(f'_shape: {_shape}')
            mns = get_connected_make_nurb_sphere_nodes(_shape)
            LOGGER.info(f'mns: {mns}')
            if mns:
                for make_nurbs_sphere_node in mns:
                    cmds.connectAttr(radius_attr_str,
                                     f'{make_nurbs_sphere_node}.radius')
            else:
                LOGGER.info(f'_shape: {_shape} is not a NurbsSphere')

                for axis in [_.upper() for _ in 'xyz']:
                    scale_attribute = f'{_shape}.localScale{axis}'
                    if cmds.objExists(scale_attribute):
                        if cmds.getAttr(scale_attribute) > 0:
                            cmds.connectAttr(radius_attr_str,
                                             scale_attribute)
    if dry:
        guide_nodes = cmds.ls(dry_names)
        assert not guide_nodes, (f'Expected no created nodes, got: '
                                 f'{guide_nodes}')
        return dry_names
    else:
        return guide


def create_guide(core_name='new_guide_node#',
                 rig_dag_type: RigDagType=RigDagType.GUIDE,
                 matrix=MAYA_IDENTITY,
                 naming_convention=DEFAULT_NAMING_CONVENTION,
                 parent=None,
                 side=None,
                 extra_part=None,
                 scale=DEFAULT_SCALE,
                 shape_direction=DEFAULT_AIM_AXIS,
                 dry: bool=False) -> Transform | list[str]:
    return _create_guide_transform(core_name=core_name,
                                   rig_dag_type=rig_dag_type,
                                   matrix=matrix,
                                   naming_convention=naming_convention,
                                   parent=parent,
                                   side=side,
                                   extra_part=extra_part,
                                   scale=scale,
                                   shape_direction=shape_direction,
                                   dry=dry)


def create_pole_vector(core_name='new_pole_vector#',
                       rig_dag_type: RigDagType=RigDagType.POLE_VECTOR,
                       matrix=MAYA_IDENTITY,
                       naming_convention=DEFAULT_NAMING_CONVENTION,
                       parent=None,
                       extra_part=None,
                       scale=DEFAULT_SCALE,
                       side=None,
                       transform_type=None):
    """
    Return a new locator item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type,
                    parent=parent,
                    matrix=matrix, scale=scale,
                    transform_type=transform_type)


def create_eye_guide(
        core_name='new_guide_node#',
        rig_dag_type: RigDagType = RigDagType.EYE_GUIDE,
        matrix: list[float] = MAYA_IDENTITY,
        naming_convention: MayaNamingConvention = DEFAULT_NAMING_CONVENTION,
        parent=None,
        side=None,
        extra_part: str = None,
        scale: tuple[float, float, float] = DEFAULT_SCALE,
        shape_direction: Vector3 = DEFAULT_AIM_AXIS,
        dry: bool=False):
    """
    Args:
        core_name:
        rig_dag_type:
        matrix: Defaults to MAYA_IDENTITY.
        naming_convention:  Defaults to DEFAULT_NAMING_CONVENTION.
        parent:
        side:
        extra_part: Defaults to ''.
        scale: Defaults to DEFAULT_SCALE.
        shape_direction: Defaults to DEFAULT_AIM_AXIS.
        dry:

    Returns:
        New guide transform
    """
    return _create_guide_transform(core_name=core_name,
                                   rig_dag_type=rig_dag_type,
                                   matrix=matrix,
                                   naming_convention=naming_convention,
                                   parent=parent, side=side,
                                   extra_part=extra_part,
                                   scale=scale,
                                   shape_preset=ShapePreset.CUBE,
                                   shape_direction=shape_direction,
                                   dry=dry)


def get_items_bounding_box(items: list[str] | list[Transform],
                           include_shapes=True, max_float=10000,
                           min_float=0.01):
    """
    Get a bounding bow based on given item's transform coordinates.
    Args:
        items:
        include_shapes: Set to True to include shapes bounding boxes to the
        overall bounding box calculation. defaults to True
        max_float:
        min_float:

    Returns:

    """
    box_min = [sys.float_info.max] * 3
    box_max = [-sys.float_info.max] * 3
    for item in items:
        world_mtx = pm.xform(item, query=True, matrix=True, ws=True)
        if include_shapes:
            shapes = get_shapes(item)
            for shape in shapes:
                shape_min, shape_max = get_shape_world_bounding_box(
                    shape=shape,
                    world_mtx=world_mtx)
                for i in range(3):
                    box_min[i] = min(box_min[i], shape_min[i])
                    box_max[i] = max(box_max[i], shape_max[i])
        else:
            world_pos = pm.xform(item, query=True, t=True, ws=True)
            for i in range(3):
                box_min[i] = min(box_min[i], world_pos[i])
                box_max[i] = max(box_max[i], world_pos[i])

    bbox = BoundingBox3(*tuple(box_min + box_max))
    # check_bbox(bbox, max_float=max_float, min_float=min_float)
    return bbox


def get_dimensions(items: list[str] | list[Transform]) -> Dimensions3:
    """
    Get the total width, height and depth dimensions of the given items list.
    Args:
        items: list of items (list)

    Returns:
        x, y and z dimensions (width, height, depth) of the given items list.
    """
    check_types(items, (str, Transform), 'items')
    for item in items:
        if pm.objExists(item) == 0:
            raise NameError(f"Item '{item}' doesn't exist.")
    b_box = get_items_bounding_box(items)
    return get_dimensions_from_b_box(b_box)


def get_item_bounding_box(item):
    bbox = get_items_bounding_box([item, ])
    return bbox


def get_items_bounding_box_center(items) -> Vector3:
    # bbox = get_item_bounding_box(item)
    bbox = get_items_bounding_box(items)
    dimensions = get_dimensions(items)
    center = []
    for i in range(3):
        center.append(bbox[i] + dimensions[i] * .5)
    return Vector3(center)


def create_plane_from_items_bounding_box(transforms: list,
                                         parent: PyNode=None):
    """
    Create a poly plane that is centered at the average of given item's
    bounding box.
    Args:
        transforms: list of transform nodes.
        parent: optional parent

    Returns:

    """
    bbox = get_items_bounding_box(transforms, include_shapes=False)
    dimensions = get_dimensions_from_b_box(bbox)
    center = get_bounding_box_center(bbox)
    transform, poly_plane_node = pm.polyPlane(width=dimensions[0],
                                              height=dimensions[2])
    pm.xform(transform, ws=True, t=center)
    if parent:
        pm.parent(transform, parent)
    return transform


def create_guide_lock(core_name='new_guide_lock#',
                      rig_dag_type: RigDagType=RigDagType.GUIDE_LOCK,
                      transform_type=None,
                      matrix=MAYA_IDENTITY,
                      naming_convention=DEFAULT_NAMING_CONVENTION,
                      parent=None,
                      side=None,
                      extra_part=None,
                      scale=DEFAULT_SCALE,
                      shape_preset=ShapePreset.AXES,
                      shape_direction=DEFAULT_AIM_AXIS,
                      line_width=DEFAULT_LINE_WIDTH):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    new_controller = dag_node(name=name,
                              parent=parent,
                              matrix=matrix,
                              scale=scale,
                              transform_type=transform_type,
                              shape_type=MayaShapeType.NURBS_CURVE,
                              shape_preset=shape_preset,
                              shape_direction=shape_direction,
                              line_width=line_width)
    shapes = new_controller.getShapes()
    if not shapes:
        raise NoShapeError(f'Expected a guide_lock with shapes, got: {shapes}')
    return new_controller


def get_source_shapes_dict(source_msh):
    """
    :param source_msh: Deformable item's transform node.
    :type source_msh: pm.nt.Transform
    :return: dict of source_msh's shapes sorted by type (orig or deformed).
    :rtype: dict
    """

    if not isinstance(source_msh, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a source_msh of type {PM_TRANSFORM_TYPES}, '
                        f'got {type(source_msh)}.')

    source_shapes = {}
    for shape_type in ('orig', 'deformed'):
        shapes = get_sorted_shapes_dict(source_msh, shape_type=shape_type)
        print_list(shapes, 'source_{}_shapes'.format(shape_type), 2)
        source_shapes[shape_type] = shapes
    return source_shapes


def transfer_shape_uvs(
        source_transform: Transform |Joint,
        destination_transform: Transform | Joint,
        transfer_uvs: int=1,
        sample_space: int=SampleSpaceEnum.WORLD,
        delete_history: bool=True,
        relock: bool=False):
    """
    transfer Uvs from a specific source shape to a destination shape.
    Args:
        source_transform:
        destination_transform:
        transfer_uvs:
        sample_space:
        delete_history:
        relock:

    Returns:
    """
    if not isinstance(source_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a {PM_TRANSFORM_TYPES} node, got '
                        f'{type(source_transform)}.')
    if not isinstance(destination_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a {PM_TRANSFORM_TYPES} node, got '
                        f'{type(destination_transform)}.')

    shape_type = MayaShapeType.MESH.value
    check_type(shape_type, str, 'shape_type')
    source_shapes = source_transform.getShapes(type=shape_type)
    dest_shapes = destination_transform.getShapes(type=shape_type)

    for source_shape in source_shapes:
        if not isinstance(source_shape, pm.nt.Mesh):
            raise TypeError(f'Expected a source_shape of type mesh shape, got: '
                            f'{source_shape} ({type(source_shape)})".')

    for dest_shape in dest_shapes:
        if not isinstance(dest_shape, pm.nt.Mesh):
            raise TypeError(f'Expected a dest_shape of type mesh shape, got: '
                            f'{dest_shape} ({type(dest_shape)})".')

    if len(source_shapes) > 1:
        raise IndexError(f'Expected only 1 source shape, got '
                         f'{len(source_shapes)}')

    # set shape states
    shape_states = get_intermediate_states(dest_shapes)
    for shape, state in shape_states.items():
        state = (shape.name() != dest_shape.name())
        set_intermediate_state(shape, state)

    # transfer uvs
    # mc.select(source_item, dest_item, replace=True)


def transfer_uv(
        source_transform, dest_transforms, transfer_uvs=1,
        sample_space=SampleSpaceEnum.WORLD, delete_history=True, relock=False):
    """
    Transfer UVs from source_msh to dest_meshes list.
    transferUVs: Controls UV set transfer.
        0 means no UV sets are transferred,
        1 means that a single UV set (specified by sourceUVSet and targetUVSet)
            is transferred
        2 means that all UV sets are transferred.

    sampleSpace: Selects which space the attribute transfer is performed in.
        0 is world space,
        1 is models space,
        4 is component-based,
        5 is topology-based.

        The default is world space.
    Args:
        source_transform: source shape holding desired UVs (shape)
        dest_transforms: destination shapes to update UVs for (shape)
        transfer_uvs:
        sample_space:
        delete_history:
        relock:

    Returns:

    """
    if not isinstance(source_transform, PM_TRANSFORM_TYPES):
        raise TypeError(f'Expected a transform or joint node, got '
                        f'{type(source_transform)}.')

    if not dest_transforms:
        raise ValueError(f'Expected dest_shapes input, got: {dest_transforms} '
                         f'({type(dest_transforms)})')
    if type(dest_transforms) not in (list, tuple):
        raise ValueError(f'Expected {(list, tuple)} input for dest_shapes, got '
                         f'{type(dest_transforms)}')

    if sample_space not in (0, 4):
        raise RuntimeError(f'sample_space should be either 0 (World) or 4 '
                           f'(Component) (Given Value: {sample_space})')

    for dest_shape in dest_transforms:
        transfer_shape_uvs(source_transform, dest_shape,
                           transfer_uvs=transfer_uvs, sample_space=sample_space,
                           delete_history=delete_history, relock=relock)


def check_source_shapes(source_msh):
    source_shapes = get_source_shapes_dict(source_msh)
    if not source_shapes.get('orig', []) and not source_shapes.get(
            'deformed', []):
        raise NoShapeError(f'No source shape found from item '
                                      f'{source_msh}.')
    source_orig_shapes = source_shapes.get('orig', [])
    if len(source_orig_shapes) > 1:
        raise TooManyShapesError(f'More than one source shape found '
                                            f'for {source_msh}',
                                                      shapes=source_orig_shapes)
    for shape_type in ('orig', 'deformed'):
        shapes = source_shapes.get(shape_type, [])
        LOGGER.info(f'shapes: {shapes}')
        for shape in shapes:
            check_shape_has_components(shape)


def get_valid_source_shape(source_msh, indent=0):
    """

    :param source_msh:
    :type source_msh: Transform
    :param indent:
    :type indent: int
    :return:
    :rtype:
    :raises:
        TooManyShapesError:
    """
    # get_source_shapes_dict(source_msh)
    ind = Indent(indent)
    source_shapes = get_source_shapes_dict(source_msh)
    LOGGER.info(f'source_shapes: {source_shapes}')
    if sys.version.startswith('2'):
        for key, value in source_shapes.items():
            LOGGER.info(f'{ind.nt(1)}{key}: {value}')
    elif sys.version.startswith('3'):
        for key, value in source_shapes.items():
            LOGGER.info(f'{ind.nt(1)}{key}: {value}')
    shapes_deformed = source_shapes.get('deformed')
    if not shapes_deformed:
        raise RuntimeError(f'No shape_deformed could be found from '
                           f'{source_msh}')
    if len(shapes_deformed) > 1:
        raise TooManyShapesError(
            f'More than one Deformed Shape was found from {source_msh}',
            shapes=shapes_deformed)
    valid_source_shape = shapes_deformed[0]

    LOGGER.info('Returning valid_source_shape: {} ({})'.format(
        valid_source_shape, type(valid_source_shape)))
    if not valid_source_shape:
        raise RuntimeError('No valid_source_shape could be found.')
    return valid_source_shape


def is_mesh(item):
    if not item:
        raise ValueError(f'Expected item, got {item}')
    if isinstance(item, pm.nt.Mesh):
        return True
    elif isinstance(item, PM_TRANSFORM_TYPES):
        shapes = item.getShapes(noIntermediate=True)
        for shape in shapes:
            if isinstance(shape, pm.nt.Mesh):
                return True
    else:
        return False


@undoable
def clean_item(item, obj_export=True, backup_grp_name=CLEAN_BACKUP_GRP):
    """
    Clean given item by exporting it as an obj file, re-importing it and
    re-applying its shaders.
    """
    pm.makeIdentity(item, apply=True, t=True, r=True, s=True, n=False, pn=True)
    pm.delete(item, ch=True)

    items = pm.ls(item.name(), long=False)
    if not items:
        raise RuntimeError(f'No item nammed "{item}" exists in the scene.')
    if len(items) > 1:
        raise RuntimeError(f'More than 1 item is nammed "{item}" in the scene.')

    # get shader
    assigned_shaders = []
    for shape in item.getShapes():
        shaders = get_assigned_shaders(shape)
        if shaders:
            assigned_shaders.extend(shaders)
    LOGGER.info(f'assigned_shaders: {assigned_shaders}')

    assigned_shaders = list(set(assigned_shaders))

    assigned_shader = None
    if assigned_shaders:
        if len(assigned_shaders) > 1:
            raise RuntimeError(f'More than one ({len(assigned_shaders)}) '
                               f'shaders are connected to item : {item}.')
        assigned_shader = assigned_shaders[0]
    # Store item_nice name, getting rid of Maya invalid caracters
    if obj_export:
        export_item(item, backup_grp_name)

    if assigned_shader:
        assign_shader([item], assigned_shader.type(), assigned_shader.name(),
                      use_existing=True)


def clean_items(items):
    if not items:
        raise RuntimeError('No items to clean were provided.')
    cleaned = [clean_item(_) for _ in items]
    if not cleaned:
        raise RuntimeError('None of the {len(items)} provided items could be '
                           'cleaned.')
    message = f'Successfully cleaned {len(cleaned)}/{len(items)} items.'
    LOGGER.info(message)
    return message


def create_locator(core_name='new_locator#',
                   rig_dag_type: RigDagType=RigDagType.LOCATOR,
                   matrix=MAYA_IDENTITY,
                   naming_convention=DEFAULT_NAMING_CONVENTION,
                   parent=None,
                   extra_part: str=None,
                   scale=DEFAULT_SCALE,
                   side=None,
                   transform_type=DEFAULT_TRANSFORM_TYPE) -> Transform:
    """
    Return a new locator item
    """
    LOGGER.info(f'core_name: {core_name}')
    LOGGER.info(f'parent: {parent}')
    LOGGER.info(f'matrix: {matrix}')
    LOGGER.info(f'extra_part: {extra_part}')

    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    LOGGER.info(f'name: {name}')
    transform = dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                         matrix=matrix, scale=scale,
                         transform_type=transform_type)
    assert isinstance(transform, Transform)
    return transform


def create_frame(
        core_name='new_controller#',
        rig_dag_type: RigDagType=RigDagType.FRAME,
        matrix=MAYA_IDENTITY,
        naming_convention=DEFAULT_NAMING_CONVENTION, parent=None, side=None,
        extra_part='', scale=DEFAULT_SCALE, shape_direction=DEFAULT_AIM_AXIS,
        shape_preset=DEFAULT_FRAME, transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side,
                                      extra_part=extra_part)
    return dag_node(name=name, rig_dag_type=rig_dag_type, parent=parent,
                    matrix=matrix, scale=scale,
                    shape_direction=shape_direction, shape_preset=shape_preset,
                    transform_type=transform_type)


def get_height_and_size_from_items(transforms) -> tuple[float, float]:
    """
    Get the bounding box of given transform's center and return it's height,
    and bigget size
    Args:
        transforms:

    Returns:

    """
    items_recursive = get_transforms_recursive(tuple(transforms))
    bbox = get_items_bounding_box(tuple(items_recursive))
    dimensions = get_dimensions_from_b_box(tuple(bbox))
    height = bbox[4]  ## max Y
    ground_dimensions = dimensions[0], dimensions[2]
    size = get_max_bounding_size(ground_dimensions)
    return height, size


def _create_constraint(constraint_type: str, leader_items: list,
                       constrained_item: pm.nt.Transform,
                       control_object: pm.nt.Transform,
                       default_leader_index: int=0,
                       enum_labels: list=None):
    """
    Args:
        constraint_type:
        leader_items:
        constrained_item:
        control_object:
        default_leader_index:
        enum_labels: list of enum labels

    Returns:

    Raises:
        IndexError: if enum_labels if not empty, and if length does not match
        leader_items' length.
    """
    if enum_labels:
        leader_length = len(leader_items)
        labels_length = len(enum_labels)
        if labels_length != leader_length:
            raise IndexError(f'Expected an enum label list of the same size '
                             f'as leader_items ({leader_length}), got: '
                             f'{labels_length}.')

    # Create control attr on control object
    add_separator(control_object,f'{constraint_type}_switch')
    if not enum_labels:
        enum_labels = get_nice_names(leader_items)
    else:
        enum_labels = get_nice_names(enum_labels)
    en = ':'.join(enum_labels)

    control_attr_name = get_control_attr_name(constraint_type)
    control_attr = add_attr(control_object, MayaAttributeType.ENUM,
                            control_attr_name, en=en, dv=default_leader_index)

    new_constraint = create_constraint(leader_items, constrained_item,
                                       constraint_type, maintain_offset=False)
    weights_aliases = get_weight_alias_list(new_constraint)

    for i, weight_alias in enumerate(weights_aliases):
        # Create network --------------------------------------
        node_name = '_'.join([constrained_item.shortName(),
                              constraint_type,
                              leader_items[i].shortName(),
                              'switch',
                              'cnd'])
        cnd_node = pm.createNode('condition', name=node_name)

        # Set Network nodes values ----------------------------
        cnd_node.firstTerm.set(i)
        cnd_node.colorIfTrueR.set(1)
        cnd_node.colorIfFalseR.set(0)

        # Connect Network input and output --------------------
        pm.connectAttr(control_attr, cnd_node.secondTerm)
        pm.connectAttr(cnd_node.outColorR, weight_alias)


def _check_constrained_items(constrained_items):
    if not constrained_items:
        raise RuntimeError('Please provide at least one constrained_item')

    # check that given constrained_items are transforms
    for item in constrained_items:
        if not isinstance(item, PM_TRANSFORM_TYPES):
            raise TypeError("Expected item of type {}, got {}".format(
                PM_TRANSFORM_TYPES, type(item)))


def _constraint_switch(
        constraint_type: str,
        leader_items: list,
        constrained_item: Transform,
        control_object: Transform,
        default_leader_index: int=0,
        maintain_offset: bool=True,
        ignore_namespaces: bool=True,
        indent: int=0):
    """

    Args:
        constraint_type: constraint type name
        leader_items: list of leader items
        constrained_item: item that should become constrained by leader items
        control_object: item that should hold the enum switch attribute
        default_leader_index: default value of the enum switch attribute
        maintain_offset:
        ignore_namespaces:
        indent:

    Returns:

    """
    leader_items = list(leader_items)
    # short_leader_items = [i.split('|')[-1] for i in leader_items]
    # if ignore_namespaces:
    #     LOGGER.debug('ignoring namespaces...')
    #     short_leader_items = [i.split(':')[-1] for i in short_leader_items]
    # LOGGER.debug('short_leader_items:')
    # for item in short_leader_items:
    #     LOGGER.debug('{}- {}'.format(SPACE, item))

    _check_leader_items(leader_items)

    # Get constrained_item's scale as a reference to compare leader_items with
    valid_leader_items = _get_valid_leader_items(
        leader_items, constrained_item, maintain_offset=maintain_offset)
    _create_constraint(constraint_type,
                       valid_leader_items,
                       constrained_item,
                       control_object,
                       default_leader_index=default_leader_index,
                       enum_labels=leader_items)


@undoable
def add_constraint_switch(
        constraint_types: list | tuple,
        leader_items: list | tuple,
        constrained_items: list | tuple,
        control_object: Transform,
        default_leader_index: int=0,
        maintain_offset: bool=True,
        ignore_namespaces: bool=True):
    """
    Args:
        constraint_types: list of item among ('point', 'parent', 'orient',
        'scale')
        leader_items: list of potential leader items
        constrained_items: list of elements to constrain
        control_object: item that will hold the switch attribute
        default_leader_index:
        maintain_offset:
        ignore_namespaces:
    """
    check_constraint_types(constraint_types)
    _check_constrained_items(constrained_items)
    _check_constrained_items_scales(constrained_items)

    for constrained_item in constrained_items:
        for constraint_type in constraint_types:
            _constraint_switch(constraint_type,
                               leader_items,
                               constrained_item,
                               control_object,
                               default_leader_index=default_leader_index,
                               maintain_offset=maintain_offset,
                               ignore_namespaces=ignore_namespaces)


@undoable
def rig_items(items: list,
              shape_preset: ShapePreset=DEFAULT_CONTROLLER,
              add_nulls: bool=True,
              direction: Vector3=DEFAULT_AIM_AXIS,
              scale: float=None,
              rig_mode: RigModeName=RigModeName.HIERARCHY,
              auto_color: bool=True,
              naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION,
              reparent: bool=True):
    """Add a controller on given item."""
    if not items:
        raise ValueError(f'Expected a list of items to rig, got {items}')

    check_type(items, list, 'items')
    check_type(shape_preset, ShapePreset, 'shape_preset')
    check_type(add_nulls, bool, 'add_nulls')
    check_type(rig_mode, RigModeName, 'rig_mode')
    if scale:
        check_type(scale, (int, float), 'scale')

    controllers = []
    followers = []
    controller_parents = {}
    parent = None

    # return controllers
    for i, item in enumerate(items):
        matrix = pm.xform(item, query=True, ws=True, matrix=True)
        scale_vector = get_item_scale_vector_from_scalar(item, scale=scale)

        # Define core_name
        item_name = item.nodeName()
        core_name = naming_convention.get_core_name(item_name)

        # Get controller's parent (usually Last controller) -------------------
        parent = get_controller_parent(item, controller_parents, parent,
                                       reparent)

        # Get side from item's name through naming_convention -----------------
        side = naming_convention.get_side_from_name(item_name)

        # Create controller ---------------------------------------------------
        controller = create_controller(core_name=core_name,
                                        matrix=matrix,
                                        naming_convention=naming_convention,
                                        parent=parent,
                                        side=side, scale=scale_vector,
                                        shape_direction=direction,
                                        shape_preset=shape_preset,
                                        transform_type=DEFAULT_TRANSFORM_TYPE)
        controller_parents[item.name()] = controller
        # -----------------------------------------------------------------

        nulls = []
        if add_nulls:
            null = add_null(controller)
            nulls.append(null)

        controllers.append(controller)

    if len(items) != len(controllers):
        raise IndexError(f'items ({len(items)}) and controllers '
                         f'({len(controllers)}) have different indexes.')

    for i, item in enumerate(items):
        # item_short = naming.get_item_short_name(item)
        # item_short = item.shortName()
        if len(pm.ls(item.shortName())) > 1:
            raise NameError(f"More than one item has short name: "
                            f"'{item.shortName()}'")
        controller = controllers[i]

        if rig_mode is RigModeName.HIERARCHY:
            parent_items(item, controller)
        elif rig_mode is RigModeName.CONNECTION:
            connect_items(item, controller)
        elif rig_mode is RigModeName.POINT_CONSTRAINT:
            pm.pointConstraint(controller, item)
        elif rig_mode is RigModeName.ORIENT_CONSTRAINT:
            pm.orientConstraint(controller, item)
        elif rig_mode is RigModeName.POINT_AND_ORIENT:
            pm.pointConstraint(controller, item)
            pm.orientConstraint(controller, item)
        elif rig_mode is RigModeName.PARENT_CONSTRAINT:
            pm.parentConstraint(controller, item)
        long_list = pm.ls(item.shortName(), long=True)
        if len(long_list) != 1:
            raise RuntimeError(f'More than one item long name found for name: '
                               f'{item.shortName()}')
        item_long = long_list[0]
        followers.append(item_long)

    if auto_color and controllers:
        set_auto_color(controllers)

    return controllers
    # return controllers, followers


def create_curve_from_transforms(
        transforms: list[Transform],
        name: str='curve_from_transforms#') -> Transform:
    """Create and return a curve generated from given transforms."""
    curve_script = get_curve_script_from_items(transforms)
    return build_curve(curve_script, name=name)


def create_rig_node(rig_dag_type: RigDagType, core_name='new_rig_node#',
                    matrix=MAYA_IDENTITY,
                    naming_convention=DEFAULT_NAMING_CONVENTION, parent=None,
                    side=None, scale=DEFAULT_SCALE,
                    shape_direction=DEFAULT_AIM_AXIS,
                    shape_preset=DEFAULT_CONTROLLER,
                    transform_type=DEFAULT_TRANSFORM_TYPE):
    """
    Return a new controller item
    """
    name = naming_convention.get_name(core_name=core_name,
                                      item_type=rig_dag_type, side=side)
    new_controller = dag_node(name=name,
                              rig_dag_type=rig_dag_type,
                              parent=parent,
                              matrix=matrix, scale=scale,
                              shape_direction=shape_direction,
                              shape_preset=shape_preset,
                              transform_type=transform_type)
    return new_controller


def rig_curve(
        long_name_curve,
        shape_preset: ShapePreset=DEFAULT_CONTROLLER,
        add_nulls: bool=True,
        base_name: str=None,
        direction: Vector3=DEFAULT_AIM_AXIS,
        scale=None,
        rig_mode: RigModeName=RigModeName.HIERARCHY,
        auto_color: bool=True,
        naming_convention: MayaNamingConvention=DEFAULT_NAMING_CONVENTION):
    """
    Rig Curve.

    Create controllers for each control vertex of the input crv.
    """
    joints = joints_from_cvs(long_name_curve, base_name=base_name,
                             parent=False, auto_side=True,
                             naming_convention=naming_convention)
    if not joints:
        raise RuntimeError(f'No joints could be created from long_name_curve '
                           f'{long_name_curve}.')
    LOGGER.info(f'rig_mode: {rig_mode}')
    rig_items(joints,
              shape_preset=shape_preset,
              add_nulls=add_nulls,
              direction=direction,
              scale=scale,
              rig_mode=rig_mode,
              auto_color=auto_color,
              naming_convention=naming_convention)


def create_snapped_controller():
    """Create Snapped Controller."""
    locators = create_snapped_locators()
    if locators:
        for locator in locators:
            controller = create_controller(
                    core_name=locator,
                    shape_preset=ShapePreset.LOCATOR_THICK,
                    shape_direction=Vector3(0, 1, 0),
                    scale=Vector3(1, 1, 1))

            pm.parent(controller, locator, relative=True)
            set_color(controller, PrefColor.LIGHT_BLUE.value)
    return locators


def add_cancel_null_parents_to_selected_transforms(self):
    """
    Create cancel nulls, that nullifies the item's transformation above
    selected transforms.
    """
    selected_transforms = get_selected_transforms()
    nulls = add_cancel_nulls(selected_transforms)
    LOGGER.info(f"Created {len(nulls)} cancel_null"
                f"{plural(nulls)} from "
                f"{len(selected_transforms)} selected_transforms")
    select_items(selected_transforms)


@undoable
def set_auto_color(items):
    """Set auto color."""
    if not items:
        raise ValueError(f'Expected a list of items to set color on, '
                         f'got {items}.')

    LOGGER.debug(f'Setting au color on {len(items)} items:')
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')

        LOGGER.debug(f"{SPACE * 2}Getting item's side...")
        side = get_item_side(item)
        if side not in SIDES:
            LOGGER.debug(f'{SPACE * 3}Unrecognized side {side}')
            LOGGER.warning(f'Unrecognized side {side}')
        for part in COLOR_SPECIALS:
            if part in str(item):
                LOGGER.debug(f'{SPACE}- {item}')
                side = SideName.SPECIAL_CENTER
        LOGGER.debug(f'{SPACE * 3}side: {side}')

        LOGGER.debug(f"{SPACE * 2}Getting corresponding color...")
        color = COLORS.get(side, DEFAULT_COLOR)
        LOGGER.debug(f"{SPACE * 3}Setting color: '{color}'")
        set_color(str(item), color)


def create_auto_up(item, auto_up_axis=(0, 1, 0),
                   naming_convention=DEFAULT_NAMING_CONVENTION):
    # up_item = pm.createNode('locator', n='tmp_auto_up_loc')
    matrix = pm.xform(item, q=True, ws=True, matrix=True)
    up_item = create_locator(core_name='auto_up',
                             matrix=matrix,
                             naming_convention=naming_convention, parent=item,
                             extra_part='tmp', side=None)
    up_item.translate.set([_ * 10 for _ in auto_up_axis])
    pm.parent(up_item, world=True)
    return up_item


@undoable
def reorient_items(items,
                   aim_axis=DEFAULT_AIM_AXIS,
                   up_axis=DEFAULT_UP_AXIS,
                   auto_up_axis=DEFAULT_UP_AXIS):
    """item, target, up_item"""
    item = None
    target = None
    up_item = None
    auto_up_item = None
    if not items:
        raise RuntimeError('Expected at least one item got {}.'.format(items))
    if len(items) == 1:
        item = items[0]
    elif len(items) == 2:
        item, target = items
        if auto_up_axis:
            auto_up_item = create_auto_up(item, auto_up_axis)
    elif len(items) == 3:
        item, target, up_item = items
    else:
        raise RuntimeError('Expected at most 3 items, got {}'.format(
            len(items)))

    if not item:
        raise RuntimeError('Expected an item, got: {}.'.format(item))

    item_is_joint = pm.objectType(item) == 'joint'
    if not target:
        LOGGER.info(
            'Since no target has been provided, item will be self oriented.')
        item.rotate.set([0, 0, 0])
        if item_is_joint:
            item.jo.set([0, 0, 0])
        return item

    item_children = pm.listRelatives(item, c=True)
    if item_children:
        item_children = pm.parent(item_children, w=True)

    target_parent = target.getParent()
    # target_parents = pm.listRelatives(target, p=True)
    if target_parent:
        # target_parent = target_parents[0]
        pm.parent(target, w=True)

    LOGGER.info('item: {}'.format(item))
    LOGGER.info('target: {}'.format(target))
    LOGGER.info('target_parent: {}'.format(target_parent))

    # Set default aim and up settings
    settings = {'aimVector': aim_axis, 'upVector': up_axis}

    # If 3 items were provided for the reorient, the third item is considered
    # as an up object and settings dict is updated accordingly
    if up_item and auto_up_item:
        raise RuntimeError('Expected either an up_item or an auto_up_item, '
                           'got both: {}'.format([up_item, auto_up_item]))

    if up_item:
        LOGGER.info('up_item: {}'.format(up_item))
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = up_item
    elif auto_up_item:
        LOGGER.info('auto_up_item: {}'.format(auto_up_item))
        settings['worldUpType'] = 'object'
        settings['worldUpObject'] = auto_up_item

    # Create constraint
    LOGGER.info("pm.aimConstraint('{}', '{}', **{})".format(
        target, item, str(settings)))

    aim_constraint = pm.aimConstraint(
        target, item, **settings)
    LOGGER.info('aim_constraint: {}'.format(aim_constraint))
    # raise RuntimeError('TMP')
    pm.delete(aim_constraint)
    if auto_up_item:
        pm.delete(auto_up_item)

    if item_is_joint:
        LOGGER.info("Freezing joint ({})'s rotates...".format(item))
        pm.makeIdentity(item, apply=True, t=False, r=True, s=False)

    if item_children:
        pm.parent(item_children, item)

    if target_parent:
        pm.parent(target, target_parent)

    LOGGER.info(
        f"Successfully re-oriented '{item}' toward '{item}' on {aim_axis} aim "
        f"axis")
    return item
