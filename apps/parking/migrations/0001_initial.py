import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("core", "0001_initial"),
        ("accounts", "0001_initial"),
        ("employees", "0001_initial"),
        ("customers", "0001_initial"),
        ("vehicles", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="ParkingLot",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=20, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("address", models.CharField(blank=True, max_length=255, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "parking_lot",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ParkingFloor",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=20)),
                ("name", models.CharField(max_length=50)),
                ("sort_order", models.IntegerField(default=1)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "lot",
                    models.ForeignKey(
                        db_column="lot_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="floors",
                        to="parking.parkinglot",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "parking_floor",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ParkingZone",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=20)),
                ("name", models.CharField(max_length=50)),
                ("description", models.TextField(blank=True, null=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "floor",
                    models.ForeignKey(
                        db_column="floor_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="zones",
                        to="parking.parkingfloor",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "parking_zone",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ParkingSlot",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=20)),
                (
                    "slot_kind",
                    models.CharField(
                        choices=[
                            ("STANDARD", "Ô tô tiêu chuẩn"),
                            ("EV_CHARGING", "Xe điện có sạc"),
                            ("VIP", "Vị trí VIP"),
                            ("ACCESSIBLE", "Người khuyết tật"),
                        ],
                        default="STANDARD",
                        max_length=20,
                    ),
                ),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("AVAILABLE", "Còn trống"),
                            ("OCCUPIED", "Có xe đỗ"),
                            ("RESERVED", "Đã đặt trước"),
                            ("CHARGING", "Đang sạc điện"),
                            ("MAINTENANCE", "Đang bảo trì"),
                        ],
                        default="AVAILABLE",
                        max_length=20,
                    ),
                ),
                ("map_row", models.SmallIntegerField(blank=True, null=True)),
                ("map_col", models.SmallIntegerField(blank=True, null=True)),
                (
                    "width",
                    models.DecimalField(decimal_places=2, default=2.5, max_digits=5),
                ),
                (
                    "length",
                    models.DecimalField(decimal_places=2, default=5.0, max_digits=5),
                ),
                (
                    "height",
                    models.DecimalField(decimal_places=2, default=2.2, max_digits=5),
                ),
                ("notes", models.TextField(blank=True, null=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "zone",
                    models.ForeignKey(
                        db_column="zone_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="slots",
                        to="parking.parkingzone",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "parking_slot",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="SlotAllowedVehicleType",
            fields=[
                ("created_at", models.DateTimeField(editable=False)),
                (
                    "slot",
                    models.ForeignKey(
                        db_column="slot_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        primary_key=True,
                        related_name="allowed_vehicle_types",
                        serialize=False,
                        to="parking.parkingslot",
                    ),
                ),
                (
                    "vehicle_type",
                    models.ForeignKey(
                        db_column="vehicle_type_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="vehicles.vehicletype",
                    ),
                ),
            ],
            options={
                "db_table": "slot_allowed_vehicle_type",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="ParkingGate",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=20)),
                ("name", models.CharField(max_length=50)),
                (
                    "direction",
                    models.CharField(
                        choices=[("IN", "Cổng vào"), ("OUT", "Cổng ra")], max_length=10
                    ),
                ),
                (
                    "camera_status",
                    models.CharField(
                        choices=[
                            ("ONLINE", "Trực tuyến"),
                            ("OFFLINE", "Ngoại tuyến"),
                            ("ERROR", "Lỗi kết nối"),
                        ],
                        default="ONLINE",
                        max_length=20,
                    ),
                ),
                ("is_auto_scan", models.BooleanField(default=True)),
                ("is_active", models.BooleanField(default=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "lot",
                    models.ForeignKey(
                        db_column="lot_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="gates",
                        to="parking.parkinglot",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "parking_gate",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="SlotReservation",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("code", models.CharField(max_length=30, unique=True)),
                (
                    "reserved_name",
                    models.CharField(blank=True, max_length=100, null=True),
                ),
                (
                    "reserved_phone",
                    models.CharField(blank=True, max_length=15, null=True),
                ),
                ("reserved_from", models.DateTimeField()),
                ("reserved_until", models.DateTimeField()),
                (
                    "status",
                    models.CharField(
                        choices=[
                            ("ACTIVE", "Có hiệu lực"),
                            ("CANCELLED", "Đã hủy"),
                            ("COMPLETED", "Đã hoàn tất"),
                            ("EXPIRED", "Hết hạn"),
                        ],
                        default="ACTIVE",
                        max_length=20,
                    ),
                ),
                ("notes", models.TextField(blank=True, null=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "slot",
                    models.ForeignKey(
                        db_column="slot_id",
                        db_constraint=False,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="reservations",
                        to="parking.parkingslot",
                    ),
                ),
                (
                    "customer",
                    models.ForeignKey(
                        blank=True,
                        db_column="customer_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="reservations",
                        to="customers.customer",
                    ),
                ),
                (
                    "vehicle",
                    models.ForeignKey(
                        blank=True,
                        db_column="vehicle_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="reservations",
                        to="vehicles.vehicle",
                    ),
                ),
                (
                    "created_by",
                    models.ForeignKey(
                        blank=True,
                        db_column="created_by",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="created_reservations",
                        to="employees.employee",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "slot_reservation",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="VehicleEntryExitLog",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("session_code", models.CharField(max_length=30, unique=True)),
                ("license_plate", models.CharField(max_length=20)),
                (
                    "license_plate_norm",
                    models.CharField(
                        blank=True, editable=False, max_length=20, null=True
                    ),
                ),
                (
                    "ai_confidence",
                    models.DecimalField(
                        blank=True, decimal_places=2, max_digits=5, null=True
                    ),
                ),
                (
                    "recognition_source",
                    models.CharField(
                        choices=[
                            ("AI", "Tự động nhận diện AI"),
                            ("MANUAL", "Nhân viên nhập tay"),
                        ],
                        default="AI",
                        max_length=20,
                    ),
                ),
                (
                    "review_status",
                    models.CharField(
                        choices=[
                            ("AUTO", "Tự động duyệt"),
                            ("VERIFIED", "Nhân viên đã xác nhận"),
                            ("DISCREPANCY", "Có sai lệch biển số"),
                        ],
                        default="AUTO",
                        max_length=20,
                    ),
                ),
                (
                    "fee_amount",
                    models.DecimalField(decimal_places=2, default=0, max_digits=12),
                ),
                ("entry_time", models.DateTimeField()),
                ("exit_time", models.DateTimeField(blank=True, null=True)),
                ("entry_image_url", models.TextField(blank=True, null=True)),
                ("exit_image_url", models.TextField(blank=True, null=True)),
                ("notes", models.TextField(blank=True, null=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                (
                    "vehicle",
                    models.ForeignKey(
                        blank=True,
                        db_column="vehicle_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="entry_exit_logs",
                        to="vehicles.vehicle",
                    ),
                ),
                (
                    "slot",
                    models.ForeignKey(
                        blank=True,
                        db_column="slot_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="entry_exit_logs",
                        to="parking.parkingslot",
                    ),
                ),
                (
                    "ticket",
                    models.ForeignKey(
                        blank=True,
                        db_column="ticket_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="entry_exit_logs",
                        to="tickets.ticket",
                    ),
                ),
                (
                    "entry_gate",
                    models.ForeignKey(
                        blank=True,
                        db_column="entry_gate_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="entries",
                        to="parking.parkinggate",
                    ),
                ),
                (
                    "exit_gate",
                    models.ForeignKey(
                        blank=True,
                        db_column="exit_gate_id",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="exits",
                        to="parking.parkinggate",
                    ),
                ),
                (
                    "entry_handled_by",
                    models.ForeignKey(
                        blank=True,
                        db_column="entry_handled_by",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="handled_entries",
                        to="employees.employee",
                    ),
                ),
                (
                    "exit_handled_by",
                    models.ForeignKey(
                        blank=True,
                        db_column="exit_handled_by",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="handled_exits",
                        to="employees.employee",
                    ),
                ),
            ],
            options={
                "db_table": "vehicle_entry_exit_log",
                "managed": False,
            },
        ),
        migrations.CreateModel(
            name="PlateBlacklist",
            fields=[
                ("id", models.BigAutoField(primary_key=True, serialize=False)),
                ("license_plate", models.CharField(max_length=20)),
                (
                    "license_plate_norm",
                    models.CharField(
                        blank=True, editable=False, max_length=20, null=True
                    ),
                ),
                ("reason", models.TextField()),
                (
                    "unpaid_amount",
                    models.DecimalField(decimal_places=2, default=0, max_digits=12),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("row_version", models.IntegerField(default=1, editable=False)),
                ("created_at", models.DateTimeField(editable=False)),
                ("updated_at", models.DateTimeField(editable=False)),
                (
                    "deleted_at",
                    models.DateTimeField(blank=True, editable=False, null=True),
                ),
                (
                    "added_by",
                    models.ForeignKey(
                        blank=True,
                        db_column="added_by",
                        db_constraint=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="blacklisted_plates",
                        to="employees.employee",
                    ),
                ),
                (
                    "deleted_by",
                    models.ForeignKey(
                        blank=True,
                        db_constraint=False,
                        editable=False,
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        related_name="+",
                        to="accounts.account",
                    ),
                ),
            ],
            options={
                "db_table": "plate_blacklist",
                "managed": False,
            },
        ),
    ]
