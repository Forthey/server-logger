"""add triggers for directories and settings tables

Revision ID: 51bc05ce741f
Revises: a253ce63a001
Create Date: 2025-07-04 20:10:02.797858

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '51bc05ce741f'
down_revision: Union[str, Sequence[str], None] = 'a253ce63a001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Create function and trigger on Settings table
    op.execute("""
        CREATE OR REPLACE FUNCTION log_settings_table_changes()
        RETURNS TRIGGER AS $$
        BEGIN
            INSERT INTO settings_audit_log(settings_id, operation)
            VALUES (
                COALESCE(NEW.id, OLD.id),
                TG_OP
            );
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER track_settings_table_changes
        AFTER INSERT OR UPDATE OR DELETE ON settings
        FOR EACH ROW EXECUTE FUNCTION log_settings_table_changes();
    """)

    # Create function and trigger on Settings-Keywords and Settings-FileExtensions tables
    op.execute("""
            CREATE OR REPLACE FUNCTION log_settings_mn_table_changes()
            RETURNS TRIGGER AS $$
            BEGIN
                INSERT INTO settings_audit_log(settings_id, operation)
                VALUES (
                    COALESCE(NEW.settings_id, OLD.settings_id),
                    TG_OP
                );
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
        """)

    op.execute("""
            CREATE TRIGGER track_settings_keywords_table_changes
            AFTER INSERT OR UPDATE OR DELETE ON keywords_settings
            FOR EACH ROW EXECUTE FUNCTION log_settings_mn_table_changes();
        """)

    op.execute("""
                CREATE TRIGGER track_settings_fileextensions_table_changes
                AFTER INSERT OR UPDATE OR DELETE ON extensions_settings
                FOR EACH ROW EXECUTE FUNCTION log_settings_mn_table_changes();
            """)

    # Create function and trigger on Directories table
    op.execute("""
        CREATE OR REPLACE FUNCTION log_directories_table_changes()
        RETURNS TRIGGER AS $$
        BEGIN
            INSERT INTO directories_audit_log(directory_id, operation)
            VALUES (
                COALESCE(NEW.id, OLD.id),
                TG_OP
            );
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    op.execute("""
        CREATE TRIGGER track_directories_table_changes
        AFTER INSERT OR UPDATE OR DELETE ON directories
        FOR EACH ROW EXECUTE FUNCTION log_directories_table_changes();
    """)


def downgrade() -> None:
    """Downgrade schema."""
    # Directories
    op.execute("""
        DROP TRIGGER track_directories_table_changes
    """)

    op.execute("""
        DROP FUNCTION log_directories_table_changes();
    """)

    # Settings mn tables
    op.execute("""
        DROP TRIGGER track_settings_fileextensions_table_changes
    """)

    op.execute("""
        DROP TRIGGER track_settings_keywords_table_changes
    """)

    op.execute("""
        DROP FUNCTION log_settings_mn_table_changes();
    """)

    # Settings
    op.execute("""
        DROP TRIGGER track_settings_table_changes
    """)

    op.execute("""
        DROP FUNCTION log_settings_table_changes();
    """)
