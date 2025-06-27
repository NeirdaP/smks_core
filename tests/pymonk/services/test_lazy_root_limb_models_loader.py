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


def test_ignore_referenced_roots():
    """Test ignore_referenced_roots Property"""
    loader = LazyRootLimbModelsLoader()
    # Verify that the ignore_referenced_roots property returns True
    assert loader.ignore_referenced_roots is True
