from sqlalchemy.orm import mapped_column, Mapped
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import Boolean,CheckConstraint, Index, ForeignKey, text
from sqlalchemy.sql import func

import uuid
from decimal import Decimal
from datetime import datetime

from app.db.base import Base
from app.db.enums import (
    KYCstatus,
    AccountType,
    TransactionType,
    TransactionStatus,
    LedgerEntryType
    )

# User Class
class User(Base) :
    __tablename__ = "users"

    __table_args__ = (
        # Index("idx_phone", "phone_number", postgresql_using="btree") ,
        Index("idx_users_kyc_status", "kyc_status", postgresql_using="btree"),
    )

    user_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        primary_key=True , 
        default= uuid.uuid4
    )

    phone_number : Mapped[str] = mapped_column(
        pg.VARCHAR(15) , 
        unique=True , 
        nullable=False
    )

    name : Mapped[str] = mapped_column(
        pg.VARCHAR(255) ,
        nullable=False
    )

    email : Mapped[str | None] = mapped_column(
        pg.VARCHAR(255) ,
        nullable=True
    )

    kyc_status : Mapped[KYCstatus] = mapped_column(
        pg.ENUM(KYCstatus, name="kyc_status_enum") , 
        nullable= False
    )

    is_active : Mapped[bool] = mapped_column(
        Boolean ,
        default=True
    )

    is_blocked : Mapped[bool] = mapped_column(
        Boolean , 
        default= False
    )

    created_at : Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True) ,
        server_default=func.now()
    )

    updated_at : Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True) ,
        server_default=func.now() ,
        onupdate= func.now()
    )

    def __repr__(self):
        return f"<User {self.user_id}>"
    

# Bank Accounts

class BankAccount(Base) :
    __tablename__ = "bank_accounts"

    __table_args__ = (
        CheckConstraint("balance >= 0", name="check_balance_non_negative") ,
        Index("idx_bank_accounts_user_id", "user_id", postgresql_using = "btree"),
        Index("idx_bank_accounts_ifsc_code", "ifsc_code", postgresql_using = "btree"),
    )

    account_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        primary_key= True,
        default=uuid.uuid4,
    )

    user_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        ForeignKey("users.user_id") ,
        nullable=False ,
    )

    bank_name : Mapped[str] = mapped_column(
        pg.VARCHAR(100) ,
        nullable=False
    )

    account_number : Mapped[str] = mapped_column(
        pg.VARCHAR(50) ,
        unique=True,
        nullable=False
    )

    ifsc_code : Mapped[str] = mapped_column(
        pg.VARCHAR(11) ,
        nullable=False
    )

    account_holder_name : Mapped[str] = mapped_column(
        pg.VARCHAR(255) ,
        nullable=False
    )

    account_type : Mapped[AccountType] = mapped_column(
        pg.ENUM(AccountType, name="account_type_enum") ,
        nullable=False
    )

    is_verified : Mapped[bool] = mapped_column(
        Boolean ,
        default=False
    )

    is_active : Mapped[bool] = mapped_column(
        Boolean ,
        default=True
    )

    verified_at : Mapped[datetime | None] = mapped_column(
        pg.TIMESTAMP(timezone=True) ,
        nullable=True
    )

    linked_at : Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True) ,
        server_default=func.now(),
    )

    balance : Mapped[Decimal] = mapped_column(
        pg.NUMERIC(15,2) ,
        nullable=False ,
        default=Decimal("0.00"),
        server_default=text("0.00")
    )

    def __repr__(self):
        return f"<BankAccount {self.account_id}>"

class VPA(Base) :

    __tablename__ = "vpas"

    __table_args__ = (
        Index("idx_vpas_user_id", "user_id", postgresql_using="btree") ,
        Index("idx_vpas_account_id", "account_id", postgresql_using="btree"),
    )

    vpa_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        primary_key=True,
        default=uuid.uuid4 ,
    )

    user_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        ForeignKey("users.user_id") ,
        nullable=False
    )

    account_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True), 
        ForeignKey("bank_accounts.account_id"),
        nullable=False
    )

    vpa : Mapped[str] = mapped_column(
        pg.VARCHAR(100),
        unique=True,
        nullable=False
    )

    is_primary : Mapped[bool] = mapped_column(
        Boolean ,
        default=False,
        server_default=text("false")
    )

    is_active : Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=text("true")
    )

    created_at : Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        server_default=func.now()
    )

    deactivated_at : Mapped[datetime | None] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=True
    )

    def __repr__(self):
        return f"<VPA {self.vpa}>"
    

class Transaction(Base) :
    __tablename__ = "transactions"

    __table_args__ = (
        Index("idx_transactions_payer_user", "payer_user_id", "initiated_at", postgresql_using = "btree"),
        Index("idx_transactions_payee_user", "payee_user_id", "initiated_at", postgresql_using = "btree"),
        Index("idx_transactions_status", "status", "initiated_at", postgresql_using = "btree"),
        # Index("idx_npci_id", "npci_transaction__id", "initiated_at", postgresql_using = "binary"),
    )

    transaction_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        primary_key=True , 
        default= uuid.uuid4
    )

    payer_user_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True) ,
        ForeignKey("users.user_id") ,
        nullable=False
    )

    payer_vpa : Mapped[str] = mapped_column(
        pg.VARCHAR(100) ,
        nullable=False
    )

    payer_account_id : Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("bank_accounts.account_id"),
        nullable=False
    )

    payer_bank : Mapped[str] = mapped_column(
        pg.VARCHAR(100) ,
        nullable=False
    )

    payee_user_id: Mapped[uuid.UUID | None] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("users.user_id"),
        nullable=True,
    )

    payee_vpa: Mapped[str] = mapped_column(
        pg.VARCHAR(100),
        nullable=False,
    )

    payee_account_id: Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("bank_accounts.account_id"),
        nullable=False,
    )

    payee_bank: Mapped[str] = mapped_column(
        pg.VARCHAR(100),
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        pg.NUMERIC(15, 2),
        nullable=False,
    )

    currency: Mapped[str] = mapped_column(
        pg.VARCHAR(3),
        nullable=False,
        default="INR",
        server_default=text("'INR'"),
    )

    transaction_type: Mapped[TransactionType] = mapped_column(
        pg.ENUM(
            TransactionType,
            name="transaction_type_enum",
        ),
        nullable=False,
    )

    status: Mapped[TransactionStatus] = mapped_column(
        pg.ENUM(
            TransactionStatus,
            name="transaction_status_enum",
        ),
        nullable=False,
        server_default=text("'INITIATED'")
    )

    npci_transaction_id: Mapped[str | None] = mapped_column(
        pg.VARCHAR(100),
        unique=True,
        nullable=True,
    )

    remarks: Mapped[str | None] = mapped_column(
        pg.VARCHAR(500),
        nullable=True,
    )

    initiated_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now()
    )

    failed_at: Mapped[datetime | None] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=True,
    )

    failure_reason: Mapped[str | None] = mapped_column(
        pg.VARCHAR(500),
        nullable=True,
    )

    reversal_transaction_id: Mapped[uuid.UUID | None] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("transactions.transaction_id"),
        nullable=True,
    )

    # TODO:
    # Compute as initiated_at + 30 seconds during object creation.
    timeout_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=False,
    )

    def __repr__(self):
        return f"<Transaction {self.transaction_id}>"
    
class LedgerEntry(Base) :

    __tablename__ = "ledger_entries"

    __table_args__ = (
        CheckConstraint("amount > 0", name="check_amount_positive"),
        Index("idx_ledger_entries_transaction", "transaction_id", postgresql_using="btree"),
        Index("idx_ledger_entries_account", "account_id", postgresql_using="btree"),
    )

    entry_id: Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    transaction_id: Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("transactions.transaction_id"),
        nullable=False,
    )

    account_id: Mapped[uuid.UUID] = mapped_column(
        pg.UUID(as_uuid=True),
        ForeignKey("bank_accounts.account_id"),
        nullable=False,
    )

    entry_type: Mapped[LedgerEntryType] = mapped_column(
        pg.ENUM(
            LedgerEntryType,
            name="ledger_entry_type_enum",
        ),
        nullable=False,
    )

    amount: Mapped[Decimal] = mapped_column(
        pg.NUMERIC(15, 2),
        nullable=False,
    )

    balance_before: Mapped[Decimal] = mapped_column(
        pg.NUMERIC(15, 2),
        nullable=False,
    )

    balance_after: Mapped[Decimal] = mapped_column(
        pg.NUMERIC(15, 2),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        pg.TIMESTAMP(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    def __repr__(self):
        return f"<LedgerEntry {self.entry_id}>"