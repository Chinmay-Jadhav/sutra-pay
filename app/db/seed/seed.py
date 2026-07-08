import asyncio
import typer

from app.db.database import get_session
from app.db.seed.users import seed_users
from app.db.seed.bank_accounts import seed_bank_accounts
from app.db.seed.vpas import seed_vpas

async def seed() :

    print("\n🌱 Starting database seeding...\n")

    async with get_session() as session :
        async with session.begin() :
            print("Seeding Users...")
            users = await seed_users(session=session)

            print("\nSeeding Bank Accounts...")
            accounts = await seed_bank_accounts(session=session, users=users)

            print("\nSeeding VPAs...")
            await seed_vpas(session=session, users=users, accounts=accounts)

    print("\n✅ Database seeded successfully!\n")

        
if __name__ == "__main__" :
    asyncio.run(seed())