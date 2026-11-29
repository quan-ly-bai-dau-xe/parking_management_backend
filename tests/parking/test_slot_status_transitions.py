import os
from types import SimpleNamespace
from typing import cast
from unittest.mock import MagicMock, patch

import django
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.test")
django.setup()

from apps.core.exceptions import BusinessAPIException  # noqa: E402
from apps.parking.models import ParkingSlot  # noqa: E402
from apps.parking.services.slots import _validate_slot_status_transition  # noqa: E402


def _make_slot(status: str, slot_id: int = 1) -> ParkingSlot:
    return cast(ParkingSlot, SimpleNamespace(id=slot_id, status=status))


class TestSlotStatusTransitionRules:
    """Kiểm thử ma trận chuyển đổi trạng thái ô đỗ cho Manager."""

    # 1. Trùng trạng thái -> HTTP 400 (PROP-4.8.3-SAME-STATUS)
    @pytest.mark.parametrize(
        "status",
        ["AVAILABLE", "MAINTENANCE", "OCCUPIED", "RESERVED"],
    )
    def test_same_status_raises_400(self, status: str) -> None:
        slot = _make_slot(status)
        with pytest.raises(BusinessAPIException) as exc_info:
            _validate_slot_status_transition(slot, status)
        assert exc_info.value.status_code == 400
        assert exc_info.value.code == "PROP-4.8.3-SAME-STATUS"

    # 2. Từ AVAILABLE -> cho phép chuyển sang MAINTENANCE, OCCUPIED, RESERVED
    @pytest.mark.parametrize("target", ["MAINTENANCE", "OCCUPIED", "RESERVED"])
    def test_from_available_allows_other_statuses(self, target: str) -> None:
        slot = _make_slot("AVAILABLE")
        _validate_slot_status_transition(slot, target)

    # 3. Từ MAINTENANCE -> chỉ cho phép AVAILABLE; chặn OCCUPIED & RESERVED
    def test_from_maintenance_allows_available(self) -> None:
        slot = _make_slot("MAINTENANCE")
        _validate_slot_status_transition(slot, "AVAILABLE")

    @pytest.mark.parametrize("target", ["OCCUPIED", "RESERVED"])
    def test_from_maintenance_blocks_occupied_and_reserved(self, target: str) -> None:
        slot = _make_slot("MAINTENANCE")
        with pytest.raises(BusinessAPIException) as exc_info:
            _validate_slot_status_transition(slot, target)
        assert exc_info.value.status_code == 409
        assert exc_info.value.code == "PROP-4.8.3-LOCKED-MAINTENANCE"

    # 4. Từ OCCUPIED -> chặn RESERVED & MAINTENANCE; AVAILABLE chỉ được khi không còn phiên mở
    @pytest.mark.parametrize("target", ["RESERVED", "MAINTENANCE"])
    def test_from_occupied_blocks_reserved_and_maintenance(self, target: str) -> None:
        slot = _make_slot("OCCUPIED")
        with pytest.raises(BusinessAPIException) as exc_info:
            _validate_slot_status_transition(slot, target)
        assert exc_info.value.status_code == 409
        assert exc_info.value.code == "PROP-4.8.3-OCCUPIED-TRANSITION"

    @patch("apps.parking.services.slots.VehicleEntryExitLog.objects.filter")
    def test_from_occupied_to_available_blocked_when_open_session_exists(
        self, mock_filter: MagicMock
    ) -> None:
        mock_filter.return_value.exists.return_value = True
        slot = _make_slot("OCCUPIED")
        with pytest.raises(BusinessAPIException) as exc_info:
            _validate_slot_status_transition(slot, "AVAILABLE")
        assert exc_info.value.status_code == 409
        assert exc_info.value.code == "PROP-4.8.3-OPEN-SESSION"

    @patch("apps.parking.services.slots.VehicleEntryExitLog.objects.filter")
    def test_from_occupied_to_available_allowed_after_checkout(
        self, mock_filter: MagicMock
    ) -> None:
        mock_filter.return_value.exists.return_value = False
        slot = _make_slot("OCCUPIED")
        _validate_slot_status_transition(slot, "AVAILABLE")

    # 5. Từ RESERVED -> chặn nếu còn booking ACTIVE hiệu lực; cho phép nếu không còn booking hiệu lực
    @pytest.mark.parametrize("target", ["AVAILABLE", "OCCUPIED", "MAINTENANCE"])
    @patch("apps.parking.services.slots.SlotReservation.objects.filter")
    def test_from_reserved_blocked_when_active_reservation_exists(
        self, mock_filter: MagicMock, target: str
    ) -> None:
        mock_filter.return_value.exists.return_value = True
        slot = _make_slot("RESERVED")
        with pytest.raises(BusinessAPIException) as exc_info:
            _validate_slot_status_transition(slot, target)
        assert exc_info.value.status_code == 409
        assert exc_info.value.code == "PROP-4.8.3-ACTIVE-RESERVATION"

    @pytest.mark.parametrize("target", ["AVAILABLE", "OCCUPIED", "MAINTENANCE"])
    @patch("apps.parking.services.slots.SlotReservation.objects.filter")
    def test_from_reserved_allowed_when_no_active_reservation(
        self, mock_filter: MagicMock, target: str
    ) -> None:
        mock_filter.return_value.exists.return_value = False
        slot = _make_slot("RESERVED")
        _validate_slot_status_transition(slot, target)
