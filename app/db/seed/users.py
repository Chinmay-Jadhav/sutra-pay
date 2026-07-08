from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models import User
from app.db.seed.data import USERS


async def seed_users(session : AsyncSession) -> dict[str,User] : 
    
    users = {}

    for user_data in USERS :

        existing_user = await session.scalar(
            select(User).where(User.phone_number == user_data["phone_number"])
        )

        if existing_user :
            print(f"✓ User exists: {existing_user.name}")

            users[user_data["key"]] = existing_user
            continue

            # need to refactor cleaning by unpacking dictionary later
        user = User(
            phone_number=user_data["phone_number"],
            name=user_data["name"],
            email=user_data["email"],
            kyc_status=user_data["kyc_status"],
            is_active=user_data["is_active"],
            is_blocked=user_data["is_blocked"],
        )

        session.add(user)

        await session.flush()

        print(f"✓ Created user: {user.name}")

        users[user_data["key"]] = user
                  
    return users