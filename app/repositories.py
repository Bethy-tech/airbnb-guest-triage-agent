from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping, Protocol

from fastapi import Depends


@dataclass(frozen=True)
class Booking:
    booking_id: str


class BookingRepository(Protocol):
    def lookup_by_id(self, booking_id: str) -> Booking | None:
        """Return a booking for an ID, or None when it does not exist."""


class DemoBookingRepository:
    """Read-only repository containing fictional bookings for local demos."""

    _bookings: Mapping[str, Booking] = MappingProxyType(
        {
            "DEMO-1001": Booking(booking_id="DEMO-1001"),
            "DEMO-1002": Booking(booking_id="DEMO-1002"),
            "DEMO-1003": Booking(booking_id="DEMO-1003"),
        }
    )

    def lookup_by_id(self, booking_id: str) -> Booking | None:
        return self._bookings.get(booking_id)


_demo_booking_repository = DemoBookingRepository()


def get_booking_repository() -> BookingRepository:
    return _demo_booking_repository
