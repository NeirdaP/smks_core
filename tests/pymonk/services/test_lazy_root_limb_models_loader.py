from unittest.mock import patch

from smks_core.src.pymonk.api.services.lazy_root_limb_models_loader import (
    LazyRootLimbModelsLoader)
from smks_core.src.pymonk.core.maya.maya_limb_models.maya_limb_model import (
    MayaLimbModel)


def test_singleton_instance():
    """Test Singleton Behavior"""
    instance1 = LazyRootLimbModelsLoader()
    instance2 = LazyRootLimbModelsLoader()

    # Verify both instances are the same (singleton pattern)
    assert instance1 is instance2


@patch('smks_core.src.pymonk.maya.maya_limb_models.utils.get_root_limb_models')
def test_lazy_loading(mock_get_root_limb_models):
    """Test root_limb_models Lazy Loading"""
    # Setup mock data
    mock_get_root_limb_models.return_value = [MayaLimbModel('root1'),
                                              MayaLimbModel('root2')]

    # Create LazyRootLimbModelsLoader instance
    loader = LazyRootLimbModelsLoader()

    # Access the root_limb_models property to trigger lazy loading
    root_limb_models = loader.root_limb_models

    # Verify that root limb models were loaded
    assert len(root_limb_models) == 2
    assert root_limb_models[0].name == 'root1'
    assert root_limb_models[1].name == 'root2'


@patch('smks_core.src.pymonk.maya.maya_limb_models.utils.get_root_limb_models')
@patch('smks_core.src.pymonk.maya.maya_limb_models.utils.cmds.objExists')
def test_remove_ghost_root_limb_models(mock_obj_exists,
                                       mock_get_root_limb_models):
    """Test _remove_ghost_root_limb_models"""
    # Setup mock data
    mock_limb_model1 = MayaLimbModel('root1')
    mock_limb_model2 = MayaLimbModel('root2')

    # Mock get_root_limb_models to return two models
    mock_get_root_limb_models.return_value = [mock_limb_model1,
                                              mock_limb_model2]

    # Mock objExists to return True for the first model and False for the second
    mock_obj_exists.side_effect = lambda obj: obj == 'root1'

    # Create LazyRootLimbModelsLoader instance
    loader = LazyRootLimbModelsLoader()

    # Access root_limb_models to trigger caching
    root_limb_models = loader.root_limb_models

    # Verify that the second model (root2) has been removed since objExists returned False
    assert len(root_limb_models) == 1
    assert root_limb_models[0].name == 'root1'


def test_ignore_referenced_roots():
    """Test ignore_referenced_roots Property"""
    loader = LazyRootLimbModelsLoader()
    # Verify that the ignore_referenced_roots property returns True
    assert loader.ignore_referenced_roots is True
