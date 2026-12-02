
from getpass import getpass
from logging.config import fileConfig

from alembic import context

from src.database import Base, create_db_engine

fileConfig(context.config.config_file_name)

password = getpass("Password: ")

settings = context.get_x_argument(as_dictionary=True)
database = settings.get("db", "matrix_migration_db")

engine = create_db_engine(password, database)

with engine.connect() as connection:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata
    )

    with context.begin_transaction():
        context.run_migrations()

engine.dispose()
