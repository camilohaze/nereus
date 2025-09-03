
from alembic import op
import sqlalchemy as sa
revision = '0001_init_jobs'
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table('jobs',
        sa.Column('id', sa.String(), primary_key=True),
        sa.Column('real_id', sa.String(), nullable=True, index=True),
        sa.Column('state', sa.String(), nullable=True, index=True),
        sa.Column('note', sa.Text(), nullable=True),
        sa.Column('artifact_dir', sa.String(), nullable=True),
        sa.Column('idempotency_key', sa.String(), nullable=True, index=True),
        sa.Column('created_at', sa.DateTime(), nullable=True, index=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True, index=True),
    )
def downgrade():
    op.drop_table('jobs')
