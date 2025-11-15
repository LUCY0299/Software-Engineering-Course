import asyncio
from app.core.database import AsyncSessionLocal
from sqlalchemy import text

async def check_db():
    async with AsyncSessionLocal() as session:
        # Check contracts
        result = await session.execute(text('SELECT COUNT(*) FROM contracts'))
        count = result.scalar()
        print(f'Total contracts in DB: {count}')
        
        # Check users
        result = await session.execute(text('SELECT COUNT(*) FROM users'))
        count = result.scalar()
        print(f'Total users in DB: {count}')
        
        # Check if contracts have data
        result = await session.execute(text('SELECT contract_id, employer_id, freelancer_id, title FROM contracts LIMIT 5'))
        rows = result.fetchall()
        print(f'\nSample contracts:')
        for row in rows:
            print(f'  - contract_id: {row[0]}, employer: {row[1]}, freelancer: {row[2]}, title: {row[3]}')

asyncio.run(check_db())
