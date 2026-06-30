import pytest
from backend.app import create_app
from backend.config import TestingConfig
from backend.models import db


@pytest.fixture
def app():
    """Create application for testing"""
    app = create_app(config=TestingConfig)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Test client"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """CLI runner"""
    return app.test_cli_runner()
