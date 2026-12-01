from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("parking", "0001_initial")]

    operations = [
        migrations.RunSQL(
            sql=(
                "ALTER TABLE slot_reservation "
                "ADD COLUMN IF NOT EXISTS ticket_type_id BIGINT NULL;"
                "ALTER TABLE slot_reservation "
                "ADD CONSTRAINT fk_reservation_ticket_type "
                "FOREIGN KEY (ticket_type_id) REFERENCES ticket_type(id) "
                "ON DELETE RESTRICT;"
            ),
            reverse_sql=(
                "ALTER TABLE slot_reservation "
                "DROP CONSTRAINT IF EXISTS fk_reservation_ticket_type;"
                "ALTER TABLE slot_reservation "
                "DROP COLUMN IF EXISTS ticket_type_id;"
            ),
        )
    ]
