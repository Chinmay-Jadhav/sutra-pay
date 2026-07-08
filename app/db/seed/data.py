from decimal import Decimal

from app.db.enums import (
    AccountType,
    KYCstatus
)

CHINMAY = "chinmay"
RAHUL = "rahul"


USERS = [
    {
        "key" : CHINMAY,
        "phone_number" : "8847799410",
        "name" : "Chinmay Jadhav",
        "email" : "chinmay@example.com",
        "kyc_status" : KYCstatus.VERIFIED,
        "is_active" : True,
        "is_blocked" : False,
    },
    {
        "key": RAHUL,
        "phone_number": "9999999992",
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "kyc_status": KYCstatus.VERIFIED,
        "is_active": True,
        "is_blocked": False,
    },
]


BANK_ACCOUNTS = [
    {
        "user_key" : CHINMAY,
        "bank_name" : "KOTAK Bank",
        "account_number" : "KOTAK00001",
        "ifsc_code" : "KTK000001",
        "account_holder_name" : "Chinmay Jadhav",
        "account_type" : AccountType.SAVINGS,
        "is_verified" : True,
        "is_active" : True,
        "balance" : Decimal("10000.00"),
    },
    {
        "user_key": RAHUL,
        "bank_name": "HDFC Bank",
        "account_number": "HDFC00000001",
        "ifsc_code": "HDFC0000001",
        "account_holder_name": "Rahul Sharma",
        "account_type": AccountType.SAVINGS,
        "is_verified": True,
        "is_active": True,
        "balance": Decimal("5000.00"),
    },
]


VPAS = [
    {
        "user_key" : CHINMAY,
        "vpa" : "chinmay@kotak",
        "is_primary" : True,
        "is_active" : True,
    },
    {
        "user_key": RAHUL,
        "vpa": "rahul@hdfc",
        "is_primary": True,
        "is_active": True,
    },
]