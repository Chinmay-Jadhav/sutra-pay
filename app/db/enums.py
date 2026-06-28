from enum import Enum

class KYCstatus(str, Enum) :
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"

class AccountType(str, Enum) :
    SAVINGS = "SAVINGS"
    CURRENT = "CURRENT"

class TransactionType(str, Enum) :
    P2P = "P2P"
    P2M = "P2M"
    COLLECT = "COLLECT"
    # SEND = "SEND"

class TransactionStatus(str, Enum) :
    INITIATED = "INITIATED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    REVERSED = "REVERSED"
    PENDING = "PENDING"

class LedgerEntryType(str, Enum) :
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"