import hashlib
import hmac
import os
import uuid
from abc import ABC, abstractmethod
from decimal import Decimal


class PaymentGateway(ABC):
    @abstractmethod
    def create_order(self, amount: Decimal, receipt: str) -> str:
        """Returns gateway payment_order_id"""
        pass

    @abstractmethod
    def verify_signature(
        self, payment_order_id: str, payment_id: str, signature: str | None
    ) -> bool:
        pass

    @abstractmethod
    def transfer_to_seller(
        self, seller_upi: str, amount: Decimal, reference_id: str
    ) -> str:
        """Returns payout_id / transfer_id"""
        pass


class MockGateway(PaymentGateway):
    def create_order(self, amount: Decimal, receipt: str) -> str:
        return f"mock_ord_{uuid.uuid4().hex[:16]}"

    def verify_signature(
        self, payment_order_id: str, payment_id: str, signature: str | None
    ) -> bool:
        # Testing mein koi bhi valid payment_id pass ho jayega
        return bool(payment_id and len(payment_id.strip()) >= 3)

    def transfer_to_seller(
        self, seller_upi: str, amount: Decimal, reference_id: str
    ) -> str:
        return f"mock_pout_{uuid.uuid4().hex[:12]}"


class RazorpayGateway(PaymentGateway):
    def __init__(self):
        self.key_secret = os.getenv("RAZORPAY_KEY_SECRET", "")

    def create_order(self, amount: Decimal, receipt: str) -> str:
        
        return f"order_rzp_{uuid.uuid4().hex[:14]}"

    def verify_signature(
        self, payment_order_id: str, payment_id: str, signature: str | None
    ) -> bool:
        if not signature or not self.key_secret:
            return False
        message = f"{payment_order_id}|{payment_id}".encode("utf-8")
        generated = hmac.new(
            self.key_secret.encode("utf-8"), message, hashlib.sha256
        ).hexdigest()
        return hmac.compare_digest(generated, signature)

    def transfer_to_seller(
        self, seller_upi: str, amount: Decimal, reference_id: str
    ) -> str:
        
        return f"pout_rzp_{uuid.uuid4().hex[:12]}"


def get_payment_gateway(name: str = "MOCK") -> PaymentGateway:
    gateways = {
        "MOCK": MockGateway,
        "RAZORPAY": RazorpayGateway,
    }
    gateway_cls = gateways.get(name.upper())
    if not gateway_cls:
        raise ValueError(f"Unsupported payment gateway: {name}")
    return gateway_cls()