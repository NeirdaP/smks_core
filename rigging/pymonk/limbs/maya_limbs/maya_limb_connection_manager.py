import pymel.core as pm
from smks_core.logging import LOGGER, Indent
from smks_core.naming_conventions import get_convention
from smks_core.rigging.pymonk.limbs.maya_limbs.maya_limb_attribute_manager \
    import MayaLimbAttributeManager
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.attribute_model \
    import AttributeModel
from smks_core.rigging.pymonk.limbs.limb_models.maya_limb_model import \
    MayaLimbModel
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_attributes import AttributesEnum as ae
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_decorators import unlock_pymel_limb
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import MissingPymelLimbAttributeError, \
    PymelLimbMultiAttributeError
from smks_core.rigging.pymonk.limbs.settings.limb_settings import LimbSettings
from smks_core.rigging.pymonk.settings.pymonk_enum import PymonkEnum
from smks_core.utils.maya.attributes import add_attr


class MayaLimbConnectionManager(MayaLimbAttributeManager):
    """
    Class that controls a Maya PymelLimb (considered a model)
    """
    def initialize_limb_model(self):
        limb_settings = self.limb_settings
        naming_convention = self.naming_convention
        global_index = self._get_next_global_index()
        is_limb_settings = isinstance(limb_settings, LimbSettings)
        LOGGER.debug(f'isinstance(settings, BaseLimb): {is_limb_settings}')
        if not isinstance(limb_settings, LimbSettings):
            raise TypeError(f'Expected settings inheriting from '
                            f'{LimbSettings}, got: {type(limb_settings)} '
                            f'inheriting from {super(limb_settings)}.')
        # naming_convention = get_convention(naming_convention_name)
        limb_type = core_name
        side = limb_settings.side
        # self._check_new_global_index(global_index)
        self.rename_existing_pymel_limbs_of_same_type(limb_type, side,
                                                      adding=True)
        # override settings increment with next available increment for
        # this limb_type and side
        limb_settings.increment = self._get_limb_type_next_increment(
            limb_type=limb_type, side=side)

        is_root = limb_type == PymonkEnum.ROOT
        self._make_sure_root_is_unique(is_root)

        if force_create:
            pymel_limb = None
        else:
            # Build pymel_limbs name
            pymel_limb_name = naming_convention.get_name(
                core_name, 'limb', side=side, extra_part='')
            pymel_limb = self.get_new_or_existing_pymel_limb(pymel_limb_name)
            limb_settings.initialize(pymel_limb,
                                     asset_name if is_root else global_index)
            self.rename_existing_pymel_limbs_of_same_type(limb_type, side)
        self._model = MayaLimbModel()

    def __init__(self,  model=None, limb_settings=None, parent=None):
        super(MayaLimbConnectionManager, self).__init__(
            model=model, limb_settings=limb_settings, parent=parent)

    def _get_source_attribute_for_connection(self, attribute_name, multi):
        ind = Indent(0)
        index = None
        try:
            pymel_attr = self.get_attribute(attribute_name)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Trying to get index from '
                             f'attribute_name...')
                LOGGER.debug(f'pymel_attr.get(): {pymel_attr.get()}')
                index = len(pymel_attr.get())
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))

            pymel_attr = self.add_attribute(attribute_name, multi=multi)
            if multi:
                LOGGER.debug(f'{ind.nt(1)}Setting index to default 0.')
                index = 0
        LOGGER.debug(f'{ind.nt(2)}index: {index}')
        return pymel_attr, index

    @unlock_pymel_limb
    def connect_attr(self, source_attr, destination_attr, lock_source=False,
                     lock_destination=False, force=False):
        """
        Unlock PymelLimb and connect given source_attr to given destination
        attr.
        :param source_attr:
        :type source_attr: pm.Attribute
        :param destination_attr:
        :type destination_attr: pm.Attribute
        :param lock_source:
        :type lock_source: bool
        :param lock_destination:
        :type lock_destination: bool
        :param force:
        :type force: bool
        :return:
        :rtype:
        """
        LOGGER.debug(f'Connecting {source_attr} -> {destination_attr} 1...')
        LOGGER.debug(f'lock_source: {lock_source}')
        LOGGER.debug(f'lock_destination: {lock_destination}')
        # if not source_attr:
        #     raise ValueError(f'Expected a source attribute, got:'
        #                      f' {source_attr}.')
        # if not destination_attr:
        #     raise ValueError(f'Expected a destination attribute, got: '
        #                      f'{destination_attr}.')
        if source_attr == destination_attr:
            raise ValueError(f'Expected different attributes for source and '
                             f'destination, got: {source_attr},'
                             f' {destination_attr}.')

        try:
            source_attr = pm.PyNode(source_attr)
        except pm.MayaNodeError:
            source_attr = self.get_attribute(source_attr)

        try:
            destination_attr = pm.PyNode(destination_attr)
        except pm.MayaNodeError:
            destination_attr = self.get_attribute(destination_attr)

        attrs = (source_attr, destination_attr)
        lock_nodes = []
        lock_attrs = []
        for attr in attrs:
            node = attr.node()
            lock_node = pm.lockNode(node, q=True, lock=True)[0]
            lock_nodes.append(lock_node)
            if lock_node:
                pm.lockNode(node, lock=False)

            lock_attr = attr.get(lock=True)
            lock_attrs.append(lock_attr)
            if lock_attr:
                attr.set(lock=False)

        LOGGER.debug(f'Connecting {source_attr} -> {destination_attr} 2...')
        pm.connectAttr(source_attr, destination_attr, lock=False, force=force)

        for attr, lock_node, lock_attr in zip(attrs, lock_nodes, lock_attrs):
            node = attr.node()
            if lock_node:
                pm.lockNode(node, lock=True)
            if lock_attr:
                attr.set(lock=True)

    @staticmethod
    def _get_element_plug_attribute(element, element_plug_attribute_name):
        """
        Add an attribute
        :param element:
        :type element:
        :param element_plug_attribute_name:
        :type element_plug_attribute_name: AttributeModel
        :return:
        :rtype: pm.Attribute
        """
        assert isinstance(element_plug_attribute_name, AttributeModel), \
            f'Expected an AttributeModel, got: {element_plug_attribute_name} ' \
            f'of type: {type(element_plug_attribute_name)}.'
        if isinstance(element, MayaLimbModel):
            limb = MayaLimbAttributeManager(element)
            element_plug_attribute = limb.add_limb_attribute(
                element_plug_attribute_name)
        else:
            LOGGER.debug(f'Adding element_plug_attribute to element '
                         f'{element}...')
            LOGGER.debug(f'element: {element}')
            element_locked = pm.lockNode(element, q=True, lock=True)
            LOGGER.debug(f'pm.lockNode(element, q=True, lock=True): '
                         f'{element_locked}')
            if True in element_locked:
                pm.lockNode(element, lock=False)
            element_plug_attribute = add_attr(
                element,
                element_plug_attribute_name.attribute_type,
                element_plug_attribute_name,
                **element_plug_attribute_name.get_kwargs())
            if True in element_locked:
                pm.lockNode(element, lock=True)
        return element_plug_attribute

    def get_connected_elements(self, attribute_name):
        """
        :param attribute_name: attribute name to search connections from
        :type attribute_name: str
        :return: all connections from given attribute or None
        :rtype: list
        :raises:
            PymelLimbAttributeError: if self has no attribute named like
            attribute_name's value.
            PymelLimbMultiAttributeError: if no connection is found from given
            attribute.
        """
        LOGGER.debug(f'Getting connected_elements from '
                     f'{self.pymel_limb}.{attribute_name}...')
        try:
            attribute = self.get_attribute(attribute_name)
            LOGGER.debug(f'attribute: {attribute}')
        except MissingPymelLimbAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))
        try:
            connections = pm.listConnections(attribute, d=True, s=False)
            LOGGER.debug(f'connections: {connections}')
            return connections
        except pm.MayaAttributeError as e:
            LOGGER.debug(str(e))
            raise PymelLimbMultiAttributeError(str(e))

    def get_connected_element(self, attribute_name):
        """
        :param attribute_name: attribute name to search a connection from
        :type attribute_name: str
        :return: first and unique connection found from given attribute
        :rtype: Pymel Maya Node
        :raises:
            PymelLimbMultiAttributeError: if given attribute has more than one
            node connected
        """
        LOGGER.debug(f'Getting connected_element from '
                     f'{self.pymel_limb}.{attribute_name}...')
        connections = self.get_connected_elements(attribute_name)
        LOGGER.debug(f'connections: {connections}')
        if not connections:
            LOGGER.debug(f'No connection found from attribute named: '
                           f'\'{attribute_name}\'.')
            LOGGER.debug('Returning None.')
            return None
        if len(connections) > 1:
            raise PymelLimbMultiAttributeError(f'Expected a single connection '
                                               f'in attribute named '
                                               f'\'{attribute_name}\', got '
                                               f'{len(connections)}.')
        LOGGER.debug(f'Returning connections[0]: {connections[0]}')
        return connections[0]

    def _connect_element(self, element, attribute_name,
                         element_plug_attribute_name=ae.LIMB_PART_TYPE,
                         multi=False):
        """
        Connect:
        self.pymel_limbs.attribute_name > element.element_plug_attribute_name.
        :param element:
        :type element:
        :param attribute_name:
        :type attribute_name:
        :param element_plug_attribute_name:
        :type element_plug_attribute_name: AttributeModel
        :param multi:
        :type multi:
        :raises
            IndexError: if multi is True, but index is None.
            PymelLimbMultiAttributeError: if pymel_attr multi state is different
            from given multi argument.
        """
        if not element:
            raise ValueError(f'Expected a Maya node element, got {element}')
        if not attribute_name:
            raise ValueError(f'Expected an attribute_name, got '
                             f'{attribute_name}')
        if not isinstance(attribute_name, str):
            raise ValueError(f'Expected an attribute_name of type '
                             f'{type(attribute_name)}, got {str}')
        ind = Indent(0)
        LOGGER.debug('Connecting element...')
        LOGGER.debug(f'{ind.nt(1)}element: {element}')
        LOGGER.debug(f'{ind.nt(1)}attribute_name: {attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}element_plug_attribute_name: '
                     f'{element_plug_attribute_name}')
        LOGGER.debug(f'{ind.nt(1)}multi: {multi}')

        # source attribute (PymelLimb)
        pymel_attr, index = self._get_source_attribute_for_connection(
            attribute_name, multi)

        # destination attribute (element)
        args = (element, element_plug_attribute_name)
        try:
            existing_connections = self.get_connected_elements(attribute_name)
            LOGGER.debug(f'element: {element}')
            LOGGER.debug(f'existing_connections: {existing_connections}')
            if element in existing_connections:
                message = (f'element {element} is already connected to '
                           f'{pymel_attr}. Skipping connection.')
                raise ConnectionError(message)
            element_plug_attribute = self.get_any_attribute(*args)
        except (MissingPymelLimbAttributeError, pm.MayaAttributeError):
            element_plug_attribute = self._get_element_plug_attribute(*args)

        is_multi = pm.addAttr(pymel_attr, q=True, multi=True)
        if is_multi != multi:
            non = 'non-' * is_multi
            raise PymelLimbMultiAttributeError(
                f'Cannot connect {pymel_attr} > {element_plug_attribute}.\n'
                f'({pymel_attr} is {non}multi).')
        if multi:
            if index is None:
                raise IndexError(f'Expected an index got {index}.')
            self.connect_attr(pymel_attr[index], element_plug_attribute,
                              lock_destination=True)
        else:
            self.connect_attr(pymel_attr, element_plug_attribute)

    def connect_single_element(self, element, attribute_model,
                               element_plug_attribute_name=ae.LIMB_PART_LABEL):
        self._connect_element(element, attribute_model,
                              element_plug_attribute_name, multi=False)

    def connect_multi_element(self, element, attribute_model,
                              element_plug_attribute_name=ae.LIMB_PART_TYPE):
        self._connect_element(element, attribute_model,
                              element_plug_attribute_name, multi=True)
