from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import BankAccount, User
from app.db.seed.data import BANK_ACCOUNTS


async def seed_bank_accounts(
    session: AsyncSession,
    users: dict[str, User],
) -> dict[str, BankAccount]:

    accounts = {}

    for account_data in BANK_ACCOUNTS:

        existing_account = await session.scalar(
            select(BankAccount).where(
                BankAccount.account_number == account_data["account_number"]
            )
        )

        if existing_account:
            print(f"✓ Bank Account exists: {existing_account.account_number}")

            accounts[account_data["user_key"]] = existing_account
            continue

        user = users[account_data["user_key"]]

        account = BankAccount(
            user_id=user.user_id,
            bank_name=account_data["bank_name"],
            account_number=account_data["account_number"],
            ifsc_code=account_data["ifsc_code"],
            account_holder_name=account_data["account_holder_name"],
            account_type=account_data["account_type"],
            is_verified=account_data["is_verified"],
            is_active=account_data["is_active"],
            balance=account_data["balance"],
        )

        session.add(account)

        await session.flush()

        print(f"✓ Created Bank Account: {account.account_number}")

        accounts[account_data["user_key"]] = account

    return accounts