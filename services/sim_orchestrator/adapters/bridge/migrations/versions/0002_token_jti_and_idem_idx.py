
from alembic import op
import sqlalchemy as sa
revision = '0002_token_jti_and_idem_idx'
down_revision = '0001_init_jobs'
branch_labels = None
depends_on = None
def upgrade():
    op.create_table('token_jti',
        sa.Column('jti', sa.String(), primary_key=True),
        sa.Column('created_at', sa.Integer(), nullable=False),
    )
    with op.batch_alter_table('jobs') as batch:
        batch.create_index('ix_jobs_idem', ['idempotency_key'], unique=False)
def downgrade():
    with op.batch_alter_table('jobs') as batch:
        batch.drop_index('ix_jobs_idem')
    op.drop_table('token_jti')
