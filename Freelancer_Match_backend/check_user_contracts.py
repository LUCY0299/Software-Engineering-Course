import asyncio
from app.core.database import AsyncSessionLocal
from sqlalchemy import text

async def check_user_contracts():
    async with AsyncSessionLocal() as session:
        # First get all users
        result = await session.execute(text('''
            SELECT user_id, email FROM users LIMIT 5
        '''))
        users = result.fetchall()
        print('Sample users:')
        for user in users:
            print(f'  - user_id: {user[0]}, email: {user[1]}')
        
        # For each user, check their contracts
        print('\n' + '='*80)
        for user_id, email in users:
            result = await session.execute(text(f'''
                SELECT COUNT(*) FROM contracts 
                WHERE employer_id = '{user_id}' OR freelancer_id = '{user_id}'
            '''))
            count = result.scalar()
            print(f'\nUser {email}:')
            print(f'  Total contracts: {count}')
            
            if count > 0:
                result = await session.execute(text(f'''
                    SELECT contract_id, employer_id, freelancer_id, title 
                    FROM contracts 
                    WHERE employer_id = '{user_id}' OR freelancer_id = '{user_id}'
                    LIMIT 3
                '''))
                contracts = result.fetchall()
                for contract in contracts:
                    print(f'    - {contract[3]} (id: {contract[0]})')

asyncio.run(check_user_contracts())
