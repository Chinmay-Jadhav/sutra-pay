from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import VPA, User, BankAccount
from app.db.seed.data import VPAS


async def seed_vpas(
    session: AsyncSession,
    users: dict[str, User],
    accounts: dict[str, BankAccount],
) -> dict[str, VPA]:

    vpas = {}

    for vpa_data in VPAS:

        existing_vpa = await session.scalar(
            select(VPA).where(
                VPA.vpa == vpa_data["vpa"]
            )
        )

        if existing_vpa:
            print(f"✓ VPA exists: {existing_vpa.vpa}")

            vpas[vpa_data["user_key"]] = existing_vpa
            continue

        user = users[vpa_data["user_key"]]
        account = accounts[vpa_data["user_key"]]

        vpa = VPA(
            user_id=user.user_id,
            account_id=account.account_id,
            vpa=vpa_data["vpa"],
            is_primary=vpa_data["is_primary"],
            is_active=vpa_data["is_active"],
        )

        session.add(vpa)

        await session.flush()

        print(f"✓ Created VPA: {vpa.vpa}")

        vpas[vpa_data["user_key"]] = vpa

    return vpas