import os
from smks_core.rigging.pymonk.builder import limb_loc_property
from smks_core.rigging.eye import exceptions
from smks_core.pipe import path_tools
from smks_core.pipe import versioning
from smks_core.utils.maya import pymel_tools
from smks_core.utils.python import json_tools
from smks_core.logging import LOGGER, SPACE, BALISE

EMPTY_MODEL = ({}, {})


class ModelController(object):
    def __init__(self):
        super(ModelController, self).__init__()
        self._eye_loc = None

    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    # Local properties
    naming_convention = limb_loc_property('naming_convention', '')
    side = limb_loc_property('side', '')

    center_item = limb_loc_property('center_item', '')
    tip_item = limb_loc_property('tip_item', '')

    # radius = limb_loc_property('radius', '')
    # primary_axis = limb_loc_property('primary_axis', '')
    # abs_primary_axis = limb_loc_property('abs_primary_axis', '')
    # secondary_axis = limb_loc_property('secondary_axis', '')

    # Groups
    root = limb_loc_property('root', '')

    global_setup_grp = limb_loc_property('global_setup_grp', '')
    msh_grp = limb_loc_property('msh_grp', '')
    system_grp = limb_loc_property('system_grp', '')
    anim_grp = limb_loc_property('anim_grp', '')
    uv_msh_grp = limb_loc_property('uv_msh_grp', '')
    build_surf_grp = limb_loc_property('build_surf_grp', '')
    revolve_build_crv_grp = limb_loc_property('revolve_build_crv_grp', '')
    revolved_surf_grp = limb_loc_property('revolved_surf_grp', '')
    loft_build_crv_grp = limb_loc_property('loft_build_crv_grp', '')
    system_msh_grp = limb_loc_property('system_msh_grp', '')
    lofted_surf_grp = limb_loc_property('lofted_surf_grp', '')

    # Rigging nodes
    eye_skin = limb_loc_property('eye_skin', '')
    ffd = limb_loc_property('ffd', '')
    pupil_revolve_surf = limb_loc_property('pupil_revolve_surf', '')
    iris_system_outer_loft_build_crv = limb_loc_property(
        'iris_system_outer_loft_build_crv', '')
    eyeball_revolve_surf = limb_loc_property(
        'eyeball_revolve_surf', '')

    # Attributes
    eyeball_tip_attr = limb_loc_property('eyeball_tip_attr', '')
    eye_radius_attr = limb_loc_property('eye_radius_attr', '')
    iris_inner_depth_attr = limb_loc_property(
        'iris_inner_depth_attr', '')

    # Build Curves
    iris_outer_loft_build_crv = limb_loc_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = limb_loc_property(
        'iris_inner_loft_build_crv', '')

    # Part specific meshes
    cornea_system_msh = limb_loc_property('cornea_system_msh', '')
    eyeball_system_msh = limb_loc_property('eyeball_system_msh', '')
    iris_system_msh = limb_loc_property('iris_system_msh', '')
    pupil_system_msh = limb_loc_property('pupil_system_msh', '')
    specular_system_msh = limb_loc_property('specular_system_msh', '')

    cornea_msh = limb_loc_property('cornea_msh', '')
    eyeball_msh = limb_loc_property('eyeball_msh', '')
    iris_msh = limb_loc_property('iris_msh', '')
    pupil_msh = limb_loc_property('pupil_msh', '')
    specular_msh = limb_loc_property('specular_msh', '')

    cornea_uv_msh = limb_loc_property('cornea_uv_msh', '')
    eyeball_uv_msh = limb_loc_property('eyeball_uv_msh', '')
    iris_uv_msh = limb_loc_property('iris_uv_msh', '')
    pupil_uv_msh = limb_loc_property('pupil_uv_msh', '')
    specular_uv_msh = limb_loc_property('specular_uv_msh', '')

    delete_history = limb_loc_property('delete_history', '')

    @property
    def current_model(self):
        return self._get_current_model()

    #  __  ___      ___    __            ___ ___       __   __   __
    # /__`  |   /\   |  | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # .__/  |  /~~\  |  | \__,     |  | |___  |  |  | \__/ |__/ .__/
    @staticmethod
    def _check_empty_model(model):
        """
        Check if given model is emprty and raised an error if so.
        """
        if model == EMPTY_MODEL:
            raise exceptions.ModelError('model is empty.')

    #  __   __              ___  ___           ___ ___       __   __   __
    # |__) |__) | \  /  /\   |  |__      |\/| |__   |  |__| /  \ |  \ /__`
    # |    |  \ |  \/  /~~\  |  |___     |  | |___  |  |  | \__/ |__/ .__/
    def _get_model_attr(self, name):
        return self.model.val_data.get(name)

    def _get_current_model(self):
        """
        Get current self.eye_loc model through set_model method
        :return: a tuple of two dicts
        :rtype: tuple
        """
        return self.eye_loc.get_model()

    def _print_model(self, model):
        LOGGER.info(BALISE)
        LOGGER.debug('Printing model...')
        safe_val_data, type_data = model
        for key, value in safe_val_data.items():
            LOGGER.info('{}\'{}\': {} ({})'.format(
                SPACE, key, value, type_data.get(key)))
        LOGGER.info(BALISE)

    def _save_model_dict_as_json(self, model_dict, name):
        file_path = path_tools.get_default_versionned_file_path(
            'model', item=name)
        LOGGER.debug('file_path: {}'.format(file_path))
        file_path = versioning.increment_path(file_path)
        LOGGER.debug('saving model at {}'.format(file_path))
        path_tools.prepare_directory(os.path.dirname(file_path))
        json_tools.write_file(model_dict, file_path, progress_callback=None)
        LOGGER.debug('Succesfully save model_dict at: {}'.format(file_path))
        return file_path

    def _export_model(self, model, name):
        """
        Save model as two json files
        :param model: any model tuple (corrent or stored model)
        :param name: name of the data to export
        """
        safe_val_data, type_data = model
        LOGGER.debug('Exporting model...')
        for model_dict, label in (
                (safe_val_data, 'safe_val'), (type_data, 'type')):
            file_path = self._save_model_dict_as_json(
                model_dict, '{}_{}'.format(name, label))
            LOGGER.debug('{}{} data: {}'.format(SPACE, label, file_path))

    #  __        __          __            ___ ___       __   __   __
    # |__) |  | |__) |    | /  `     |\/| |__   |  |__| /  \ |  \ /__`
    # |    \__/ |__) |___ | \__,     |  | |___  |  |  | \__/ |__/ .__/
    # def _set_current_model_from_current_eye_loc(self):
    #     self._set_current_model_from_loc(self.current_eye_loc)

    def print_model_from_loc(self, loc):
        LOGGER.info('Printing model from self.eye_loc...')
        LOGGER.info('self.eye_loc: {}'.format(self.eye_loc))

        model_from_loc = self.eye_loc.get_model()
        try:
            self._check_empty_model(model_from_loc)
        except exceptions.ModelError as e:
            raise exceptions.ModelError('Stored {}'.format(e))
        LOGGER.info('{}model_from_loc: {}'.format(SPACE * 2, model_from_loc))

        namespace = pymel_tools.get_namespace(loc)
        LOGGER.debug('{}namespace: {}'.format(SPACE * 2, namespace))
        self._print_model(model_from_loc)

    def print_current_eye_loc_model(self):
        LOGGER.info(BALISE)
        LOGGER.info('Printing selected eye loc model...')
        self.print_model_from_loc(self.current_eye_loc)

    def print_current_model(self):
        """
        Print self.current_model
        """
        LOGGER.info(BALISE)
        LOGGER.info('Printing current model...')
        try:
            self._check_empty_model(self.current_model)
        except exceptions.ModelError as e:
            raise exceptions.EmptyModelError('Current {}'.format(e))
        LOGGER.info('{}self.current_model: {}'.format(
            SPACE, self.current_model))
        self._print_model(self.current_model)

    def export_current_model(self):
        """
        Export current model as a json file
        """
        LOGGER.debug('Exporting current model...')
        self._export_model(self.current_model, 'eye_rig_current_model')

    # def compare_models(self):
    #     LOGGER.info('Comparing models...')
    #     c_val_data, c_type_data = self.current_model
    #     l_val_data, l_type_data = self._get_model_from_loc(
    #         self.current_eye_loc)

    #     settings = {
    #         'val_data': (c_val_data, l_val_data),
    #         'type_data': (c_type_data, l_type_data),
    #     }
    #     for dict_type, dicts in settings.iteritems():
    #         LOGGER.info('{}{}'.format(SPACE, BALISE))
    #         LOGGER.info('{}- {}'.format(SPACE, dict_type))
    #         differences = dict_tools.compare_dicts(*dicts)
    #         dict_tools.print_differences(differences, indent=2)
    #         LOGGER.info('{}{}'.format(SPACE, BALISE))
    #         LOGGER.info('')
