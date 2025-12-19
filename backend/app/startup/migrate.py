import logging
from typing import Generator, Tuple
from pathlib import Path
from contextlib import contextmanager
from sqlalchemy.engine import Connection
from sqlalchemy import create_engine
from alembic.config import Config
from alembic.migration import MigrationContext
from alembic.config import main as alembic_main

logger = logging.getLogger(__name__)


class DatabaseMigrate:
    def __init__(self, db_url: str):
        self.db_url = db_url
        self.alembic_cfg = self._get_alembic_config()

    def _get_alembic_config(self) -> Config:
        project_root = Path(__file__).resolve().parents[2]
        alembic_cfg = Config(project_root / "alembic.ini")
        alembic_cfg.set_main_option("sqlalchemy.url", self.db_url)
        return alembic_cfg

    @contextmanager
    def database_connection(self) -> Generator[Connection, None, None]:
        """
        Context manager for database connections with timeout

        Yields:
            SQLAlchemy connection object
        """
        engine = create_engine(
            self.db_url, connect_args={"connect_timeout": 3}  # 设置连接超时为3秒
        )
        try:
            with engine.connect() as connection:
                yield connection
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            raise

    def check_migration_needed(self):
        with self.database_connection() as connection:
            context = MigrationContext.configure(connection)
            current_rev = context.get_current_revision()
            heads = context.get_current_heads()
        if not heads:
            logger.warning(
                "No migration heads found. Database might not be initialized."
            )
            return True, current_rev or "None", "head"
        head_rev = heads[0]
        return current_rev != head_rev, current_rev or "None", head_rev

    def run_migrations(self) -> None:
        try:
            needs_migration, current_rev, head_rev = self.check_migration_needed()
            if needs_migration:
                logger.info(
                    f"Current revision: {current_rev}, upgrading to: {head_rev}"
                )
                self.alembic_cfg.set_main_option("sqlalchemy.url", self.db_url)
                alembic_main(
                    argv=["--raiseerr", "upgrade", "head"], config=self.alembic_cfg
                )
                logger.info("Database migrations completed successfully")
            else:
                logger.info(f"Database is already at the latest version: {current_rev}")
        except Exception as e:
            logger.error(f"Error during database migration: {e}")
            raise
