import logging
from smks_core.rigging.eye.tools import format_value, get_stored_model
from smks_core.rigging.eye.tools import model_property
from smks_core.rigging.eye import model
import pprint


SPACE = ' ' * 4


class ModelController(object):
    def __init__(self):
        super(ModelController, self).__init__()
        self.model = model.EyeModel()
        # self.set_naming_convention(None)

    #       __   __   ___          __   __   __   __   ___  __  ___    ___  __
    # |\/| /  \ |  \ |__  |       |__) |__) /  \ |__) |__  |__)  |  | |__  /__`
    # |  | \__/ |__/ |___ |___    |    |  \ \__/ |    |___ |  \  |  | |___ .__/

    # Local properties
    naming_convention = model_property('naming_convention', '')
    center_item = model_property('center_item', '')
    tip_item = model_property('tip_item', '')

    side = model_property('side', '')
    radius = model_property('radius', '')
    primary_axis = model_property('primary_axis', '')
    abs_primary_axis = model_property('abs_primary_axis', '')
    secondary_axis = model_property('secondary_axis', '')

    # Groups
    root = model_property('root', '')

    global_setup_grp = model_property('global_setup_grp', '')
    msh_grp = model_property('msh_grp', '')
    system_grp = model_property('system_grp', '')
    anim_grp = model_property('anim_grp', '')
    uv_msh_grp = model_property('uv_msh_grp', '')
    build_surf_grp = model_property('build_surf_grp', '')

    # Rigging nodes
    eye_loc = model_property('eye_loc', '')

    eye_skin = model_property('eye_skin', '')
    ffd = model_property('ffd', '')
    pupil_revolve_surf = model_property('pupil_revolve_surf', '')
    iris_system_outer_loft_build_crv = model_property(
        'iris_system_outer_loft_build_crv', '')
    eyeball_revolve_surf = model_property(
        'eyeball_revolve_surf', '')

    # Attributes
    # val_data_attr = model_property('val_data_attr', '')
    # type_data_attr = model_property('type_data_attr', '')
    eyeball_tip_attr = model_property('eyeball_tip_attr', '')
    eye_radius_attr = model_property('eye_radius_attr', '')
    iris_inner_depth_attr = model_property(
        'iris_inner_depth_attr', '')
    # Data
    # val_data = model_property('val_data')
    # safe_val_data = model_property('safe_val_data')
    # type_data = model_property('type_data')

    # Build Curves
    iris_outer_loft_build_crv = model_property(
        'iris_outer_loft_build_crv', '')
    iris_inner_loft_build_crv = model_property(
        'iris_inner_loft_build_crv', '')

    # Part specific meshes
    cornea_system_msh = model_property('cornea_system_msh', '')
    eyeball_system_msh = model_property('eyeball_system_msh', '')
    iris_system_msh = model_property('iris_system_msh', '')
    pupil_system_msh = model_property('pupil_system_msh', '')
    specular_system_msh = model_property('specular_system_msh', '')

    cornea_msh = model_property('cornea_msh', '')
    eyeball_msh = model_property('eyeball_msh', '')
    iris_msh = model_property('iris_msh', '')
    pupil_msh = model_property('pupil_msh', '')
    specular_msh = model_property('specular_msh', '')

    cornea_uv_msh = model_property('cornea_uv_msh', '')
    eyeball_uv_msh = model_property('eyeball_uv_msh', '')
    iris_uv_msh = model_property('iris_uv_msh', '')
    pupil_uv_msh = model_property('pupil_uv_msh', '')
    specular_uv_msh = model_property('specular_uv_msh', '')

    @property
    def val_data(self):
        return self.model.val_data

    @property
    def safe_val_data(self):
        return self.model.safe_val_data

    @property
    def type_data(self):
        return self.model.type_data

    def _get_current_model(self):
        return self.model.safe_val_data, self.model.type_data

    @staticmethod
    def _get_stored_model(eye_loc):
        stored_model = get_stored_model(eye_loc)
        return stored_model

    def _print_model(self, stored_model):
        logging.info('Printing stored model...')
        val_data, type_data = stored_model
        logging.info('val_data:')
        pprint.pprint(val_data)
        # logging.info('safe_val_data:')
        # pprint.pprint(safe_val_data)
        logging.info('type_data:')
        pprint.pprint(type_data)

    def _set_model(self, stored_model, namespace):
        logging.debug('Setting self.mode from stored_model...')

        logging.debug('self.model.__dict__ (before):')
        # pprint.pprint(self.model.__dict__)

        val_data, type_data = stored_model

        logging.debug('{}Setting {} val_data and {} type_data)...'.format(
            SPACE, len(val_data), len(type_data)))
        logging.debug('val_data:')
        # pprint.pprint(val_data)
        logging.debug('type_data:')
        # pprint.pprint(type_data)

        for key, value in val_data.iteritems():
            logging.debug("{}- '{}': {} ({})".format(
                SPACE, key, value, type_data.get(key)))
            _type = type_data.get(key)

            typed_value = format_value(value, _type, ns=namespace)
            if value is not None and typed_value is None:
                raise ValueError(
                    'Got {} as input, and {} as output.'.format(
                        value, typed_value))
            self.model.set(key, typed_value)

        logging.debug('self.model.__dict__ (after):')
        # pprint.pprint(self.model.__dict__)

        for part in self.builders:
            for suffix in ('msh', 'uv_msh'):
                name = '{}_{}'.format(part.name, suffix)
                value = self.model.get(name)
                logging.debug('Setting attr {} to value {}'.format(
                    name, value))
                setattr(self, name, value)
