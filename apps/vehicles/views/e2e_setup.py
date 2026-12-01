"""E2E test setup endpoint for creating a fresh periodic-ticket vehicle."""

from __future__ import annotations

import uuid

from django.db import transaction
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.customers.models import Customer
from apps.parking.models import ParkingSlot
from apps.tickets.models import Ticket, TicketType
from apps.tickets.services.tickets import create_ticket
from apps.vehicles.models import Vehicle, VehicleType


class E2EPeriodicVehicleSetupView(APIView):
    """Create a fresh customer, vehicle, and active periodic ticket for E2E tests."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        with transaction.atomic():
            reserved_slot_ids = Ticket.objects.filter(
                deleted_at__isnull=True, slot_id__isnull=False
            ).values_list("slot_id", flat=True)
            slot = (
                ParkingSlot.objects.filter(deleted_at__isnull=True)
                .filter(status__iexact="available")
                .exclude(id__in=reserved_slot_ids)
                .select_related("zone__floor")
                .first()
            )
            if slot is None:
                slot = (
                    ParkingSlot.objects.filter(deleted_at__isnull=True)
                    .exclude(status__iregex=r"^(occupied|maintenance|reserved)$")
                    .exclude(id__in=reserved_slot_ids)
                    .select_related("zone__floor")
                    .first()
                )
            if slot is None:
                return Response(
                    {"detail": "No available parking slot found for E2E setup."},
                    status=status.HTTP_409_CONFLICT,
                )

            vehicle_type = (
                VehicleType.objects.filter(name__icontains="ô tô").first()
                or VehicleType.objects.first()
            )
            ticket_type = (
                TicketType.objects.filter(name__icontains="tháng").first()
                or TicketType.objects.filter(name__icontains="năm").first()
                or TicketType.objects.first()
            )
            if vehicle_type is None or ticket_type is None:
                return Response(
                    {"detail": "Missing vehicle_type or ticket_type in database."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            uid = uuid.uuid4().hex[:6].upper()
            digits = str(uuid.uuid4().int)[:6]
            license_plate = f"75V-{digits[:5]}"
            while Vehicle.objects.filter(license_plate=license_plate).exists():
                digits = str(uuid.uuid4().int)[:6]
                license_plate = f"75V-{digits[:5]}"

            customer = Customer.objects.create(
                code=f"KHE{uid}",
                full_name=f"Khách Hàng Kiểm Thử {uid}",
                phone=f"0901{digits}",
                identity_card_number=f"079090{digits}",
            )
            vehicle = Vehicle.objects.create(
                code=f"XEE{uid}",
                license_plate=license_plate,
                model_name="VF 9 Plus",
                brand="VinFast",
                vehicle_type=vehicle_type,
                customer=customer,
            )
            ticket = create_ticket(
                {
                    "ticket_type_id": ticket_type.id,
                    "customer_id": customer.id,
                    "vehicle_id": vehicle.id,
                    "slot_id": slot.id,
                },
                actor_id=request.user.id,
            )

            return Response(
                {
                    "license_plate": vehicle.license_plate,
                    "owner_name": customer.full_name,
                    "ticket_code": ticket.code,
                    "slot_code": slot.code,
                    "floor_name": slot.zone.floor.name if slot.zone and slot.zone.floor else "",
                },
                status=status.HTTP_201_CREATED,
            )
