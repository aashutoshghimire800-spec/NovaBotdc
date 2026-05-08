from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from core.config import settings
from database.models import Base

# Create async engine
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True
)

# Create async session factory
async_session = async_sessionmaker(
    engine, 
    expire_on_commit=False, 
    class_=AsyncSession
)

async def init_db():
    """Initializes the database schema."""
    async with engine.begin() as conn:
        # For production with migrations, use Alembic. 
        # For this implementation, we'll create all tables if they don't exist.
        await conn.run_sync(Base.metadata.create_all)
