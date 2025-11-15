"""
Reset database script to clear all data
Use this to clean database before seeding
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, engine, Base


async def reset_database():
    """Drop all tables and recreate them"""
    print("🗑️  Resetting database...\n")
    
    # Drop all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        print("✅ Dropped all existing tables\n")
        
        # Recreate all tables
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Created all tables\n")
    
    print("✨ Database reset completed successfully!")
    print("🚀 Ready to seed new data!\n")


async def main():
    """Main entry point"""
    try:
        await reset_database()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
