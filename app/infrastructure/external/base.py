from abc import ABC, abstractmethod
from typing import Any


class ExternalServiceBase(ABC):
    """
    Base class for all external service integrations (cloud providers,
    third-party APIs, messaging queues, etc.).

    Each integration should subclass this, implement `health_check`,
    and add service-specific methods.

    Example subclasses to add here:
      - S3Service(ExternalServiceBase)     -> app/infrastructure/external/s3.py
      - SendGridService(ExternalServiceBase) -> app/infrastructure/external/sendgrid.py
      - StripeService(ExternalServiceBase) -> app/infrastructure/external/stripe.py
    """

    @abstractmethod
    def health_check(self) -> bool:
        """Return True if the external service is reachable."""
