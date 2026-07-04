from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import get_settings
from app.db.base import Base

# Import all models so Base.metadata is fully populated for autogenerate.
from app.models.user import User  # noqa: F401
from app.models.email_thread import EmailThread  # noqa: F401
from app.models.calendar_event import CalendarEvent  # noqa: F401
from app.models.knowledge_document import KnowledgeDocument  # noqa: F401
from app.models.prep_brief import PrepBrief  # noqa: F401
from app.models.proposed_action import ProposedAction  # noqa: F401
from app.models.followup import Followup  # noqa: F401
from app.models.user_preference import UserPreference  # noqa: F401
from app.models.agent_action_log import AgentActionLog  # noqa: F401
from app.models.feedback import Feedback  # noqa: F401

config = context.config
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
