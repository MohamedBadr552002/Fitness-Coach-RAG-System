import pytest

from src.config.settings import settings
from src.core.controllers.database.managers import postgress_manager
from src.core.controllers.database.managers.postgress_manager import PostgresManager
from src.core.utils.authentication import AuthManager


def test_auth_manager_hashes_and_verifies_password():
    password = "super-secret"
    hashed_password = AuthManager.hash_password(password)

    assert hashed_password != password
    assert AuthManager.verify_password(password, hashed_password)
    assert not AuthManager.verify_password("wrong-password", hashed_password)


def test_settings_loads_default_values_when_env_missing(monkeypatch):
    for key in [
        "APP_NAME",
        "VERSION",
        "DESCRIPTION",
        "DEBUG",
        "DB_HOST",
        "DB_PORT",
        "DB_USER",
        "DB_PASSWORD",
        "DB_NAME",
        "SECRET_KEY",
        "ALGORITHM",
        "ACCESS_TOKEN_EXPIRE_HOURS",
    ]:
        monkeypatch.delenv(key, raising=False)

    config = settings()

    assert config.APP["APP_NAME"] == "Fitness Coach RAG"
    assert config.DB["DB_HOST"] == "localhost"
    assert config.SECTRETS["ALGORITHM"] == "HS256"


@pytest.fixture
def manager(tmp_path, monkeypatch):
    db_path = tmp_path / "fitness-test.db"
    db_url = f"sqlite:///{db_path}"

    monkeypatch.setattr(postgress_manager, "database_exists", lambda url: False)
    monkeypatch.setattr(postgress_manager, "create_database", lambda url: None)

    instance = PostgresManager(db_url)
    yield instance
    instance.disconnect()


def test_postgres_manager_can_create_and_authenticate_user(manager):
    user = manager.create_user("alice", "alice@example.com", "password123", phone="12345", age=30)

    assert user["username"] == "alice"
    assert user["email"] == "alice@example.com"
    assert user["phone"] == "12345"
    assert user["age"] == 30
    assert manager.authenticate_user("alice", "password123")
    assert manager.get_user_by_username("alice")["username"] == "alice"


def test_postgres_manager_can_manage_conversations_and_messages(manager):
    user = manager.create_user("bob", "bob@example.com", "password456")
    conversation = manager.create_conversation("conv-001", user["id"])

    assert conversation.conversation_id == "conv-001"

    message = manager.add_message_to_conversation("conv-001", "user", "hello there")
    assert message.content == "hello there"

    messages = manager.get_conversation_messages("conv-001")
    assert len(messages) == 1
    assert messages[0].content == "hello there"
