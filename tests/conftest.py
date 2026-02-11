"""Test configuration."""

import pytest


@pytest.fixture
def sample_ci_failure_event():
    """Sample CI failure event for testing."""
    return {
        "event_type": "ci_failure",
        "source": "jenkins",
        "repo": "backend-service",
        "environment": "staging",
        "logs": "ModuleNotFoundError: requests",
        "error_message": "Build failed",
        "metadata": {
            "build_id": "12345",
            "branch": "main",
        }
    }


@pytest.fixture
def sample_infra_drift_event():
    """Sample infrastructure drift event for testing."""
    return {
        "event_type": "infra_drift",
        "source": "terraform",
        "environment": "production",
        "metadata": {
            "workspace": "prod-us-east-1",
            "drifted_resources": ["aws_security_group.web"],
        }
    }
