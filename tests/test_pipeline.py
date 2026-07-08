import pytest
import os

def test_project_structure():
    """Verify that vital MLOps data directories exist."""
    assert os.path.exists("frontend")
    assert os.path.exists("backend")
    assert os.path.exists("ml-pipeline")

def test_baseline_logic():
    """Quick check on core dummy constants for calculation layers."""
    test_lag = 3500.0
    assert test_lag > 0