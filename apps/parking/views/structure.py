"""
Parking Lot Structure View.
Returns hierarchical parking layout: Floor -> Zones -> Slots.
"""

from __future__ import annotations

from typing import Any

from django.db.models import Prefetch
from django.utils import timezone
from drf_spectacular.utils import extend_schema
from rest_framework import serializers, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.exceptions import BusinessAPIException
from apps.core.permissions import IsEmployeeOrManager
from apps.parking.models import (
    ParkingFloor,
    ParkingSlot,
    ParkingZone,
    SlotReservation,
    VehicleEntryExitLog,
)


class StructureSlotSerializer(serializers.Serializer):
    """Serializer ô đỗ xe trong cấu trúc phân cấp."""

    id = serializers.IntegerField(help_text="ID vị trí đỗ")
    code = serializers.CharField(help_text="Mã vị trí đỗ")
    slot_number = serializers.IntegerField(help_text="Số thứ tự ô đỗ")
    status = serializers.CharField(help_text="Trạng thái ô đỗ")
    status_display = serializers.CharField(help_text="Mô tả trạng thái hiển thị")
    is_occupied = serializers.BooleanField(help_text="Có xe đỗ hay không")
    row = serializers.CharField(help_text="Dãy đỗ (A, B, C...)")
    label = serializers.CharField(help_text="Nhãn hiển thị")  # type: ignore[assignment]
    active_reservation = serializers.DictField(allow_null=True)
    open_session = serializers.DictField(allow_null=True)
    license_plate = serializers.CharField(allow_null=True, allow_blank=True)


class StructureZoneSerializer(serializers.Serializer):
    """Serializer khu vực đỗ xe trong cấu trúc phân cấp."""

    id = serializers.IntegerField(help_text="ID khu vực")
    code = serializers.CharField(help_text="Mã khu vực")
    name = serializers.CharField(help_text="Tên khu vực")
    total_slots = serializers.IntegerField(help_text="Tổng số ô đỗ trong khu")
    slots = StructureSlotSerializer(many=True)


class StructureFloorSerializer(serializers.Serializer):
    """Serializer tầng đỗ xe trong cấu trúc phân cấp."""

    id = serializers.IntegerField(help_text="ID tầng")
    code = serializers.CharField(help_text="Mã tầng")
    name = serializers.CharField(help_text="Tên tầng")
    total_slots = serializers.IntegerField(help_text="Tổng số ô đỗ trong tầng")
    zones = StructureZoneSerializer(many=True)


def _serialize_reservation(slot: ParkingSlot) -> dict[str, Any] | None:
    reservations = getattr(slot, "structure_active_reservations", [])
    reservation = reservations[0] if reservations else None
    if not reservation:
        return None

    ticket_type = getattr(reservation, "ticket_type", None)
    return {
        "id": reservation.id,
        "code": reservation.code,
        "reserved_name": reservation.reserved_name,
        "reserved_phone": reservation.reserved_phone,
        "reserved_from": reservation.reserved_from.isoformat(),
        "reserved_until": reservation.reserved_until.isoformat(),
        "status": reservation.status,
        "vehicle_id": reservation.vehicle_id,
        "license_plate": getattr(reservation.vehicle, "license_plate", None),
        "ticket_type_id": reservation.ticket_type_id,
        "ticket_type_code": ticket_type.code if ticket_type else None,
        "ticket_type_name": ticket_type.name if ticket_type else None,
        "ticket_type_duration_days": ticket_type.duration_days if ticket_type else None,
    }


def _serialize_session(slot: ParkingSlot) -> dict[str, Any] | None:
    sessions = getattr(slot, "structure_open_sessions", [])
    session = sessions[0] if sessions else None
    if not session:
        return None
    ticket = getattr(session, "ticket", None)
    ticket_type = getattr(ticket, "ticket_type", None) if ticket else None
    ticket_status = (
        "EXPIRED"
        if ticket and ticket.effective_to and ticket.effective_to <= timezone.now()
        else (ticket.status if ticket else None)
    )
    return {
        "id": session.id,
        "session_code": session.session_code,
        "entry_time": session.entry_time.isoformat(),
        "vehicle_id": session.vehicle_id,
        "license_plate": session.license_plate,
        "ticket_id": session.ticket_id,
        "ticket_type": ticket_type.code if ticket_type else None,
        "ticket_type_name": ticket_type.name if ticket_type else None,
        "ticket_status": ticket_status,
        "ticket_effective_to": (
            ticket.effective_to.isoformat()
            if ticket and ticket.effective_to
            else None
        ),
    }


def _get_slot_plate(slot: ParkingSlot) -> str | None:
    session = _serialize_session(slot)
    if session:
        return session["license_plate"]
    reservation = _serialize_reservation(slot)
    return reservation["license_plate"] if reservation else None


def build_parking_structure_data() -> list[dict[str, Any]]:
    """Build hierarchical 3-level parking layout: Floor -> Zones -> Slots."""
    floors = (
        ParkingFloor.objects.filter(deleted_at__isnull=True)
        .prefetch_related(
            Prefetch(
                "zones",
                queryset=ParkingZone.objects.filter(deleted_at__isnull=True).order_by(
                    "code"
                ),
            ),
            Prefetch(
                "zones__slots",
                queryset=ParkingSlot.objects.filter(deleted_at__isnull=True)
                .prefetch_related(
                    Prefetch(
                        "reservations",
                        queryset=SlotReservation.objects.filter(
                            deleted_at__isnull=True,
                            status="ACTIVE",
                            reserved_until__gt=timezone.now(),
                        ).select_related("customer", "vehicle", "ticket_type").order_by("reserved_until"),
                        to_attr="structure_active_reservations",
                    ),
                    Prefetch(
                        "entry_exit_logs",
                        queryset=VehicleEntryExitLog.objects.filter(
                            exit_time__isnull=True,
                        ).select_related("vehicle", "ticket", "ticket__ticket_type").order_by("-entry_time"),
                        to_attr="structure_open_sessions",
                    ),
                )
                .order_by("code", "id"),
            ),
        )
        .order_by("sort_order", "id")
    )

    data: list[dict[str, Any]] = []
    for floor in floors:
        floor_slot_count = 0
        floor_dict: dict[str, Any] = {
            "id": floor.id,
            "code": floor.code,
            "name": floor.name,
            "total_slots": 0,
            "zones": [],
        }
        for zone in floor.zones.all():
            zone_slots = list(zone.slots.all())
            zone_slot_count = len(zone_slots)
            floor_slot_count += zone_slot_count

            zone_dict: dict[str, Any] = {
                "id": zone.id,
                "code": zone.code,
                "name": zone.name,
                "total_slots": zone_slot_count,
                "slots": [],
            }
            for idx, slot in enumerate(zone_slots, start=1):
                digits = "".join(filter(str.isdigit, str(slot.code)))
                slot_num = int(digits) if digits else idx
                zone_dict["slots"].append(
                    {
                        "id": slot.id,
                        "code": slot.code,
                        "slot_number": slot_num,
                        "status": slot.status,
                        "status_display": slot.get_status_display()
                        if hasattr(slot, "get_status_display")
                        else slot.status,
                        "is_occupied": slot.status == "OCCUPIED",
                        "row": slot.code[0] if slot.code else "A",
                        "label": f"{zone.code}-{slot.code}",
                        "active_reservation": _serialize_reservation(slot),
                        "open_session": _serialize_session(slot),
                        "license_plate": _get_slot_plate(slot),
                    }
                )
            floor_dict["zones"].append(zone_dict)

        floor_dict["total_slots"] = floor_slot_count
        data.append(floor_dict)

    return data


class ParkingStructureView(APIView):
    """
    Lấy sơ đồ bãi đỗ xe phân cấp: Tầng -> Khu vực -> Ô đỗ.
    """

    permission_classes = [IsAuthenticated, IsEmployeeOrManager]

    @extend_schema(
        operation_id="parking_structure_list",
        tags=["Parking"],
        summary="Sơ đồ cấu trúc bãi đỗ xe",
        description="Lấy sơ đồ bãi đỗ xe phân cấp 3 bậc: Tầng -> Khu vực -> Ô đỗ.",
        responses={200: StructureFloorSerializer(many=True)},
    )
    def get(self, request: Request) -> Response:
        return Response(build_parking_structure_data(), status=status.HTTP_200_OK)
