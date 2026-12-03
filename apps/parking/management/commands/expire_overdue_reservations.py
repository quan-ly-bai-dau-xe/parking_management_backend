from django.core.management.base import BaseCommand

from apps.parking.services.reservations import expire_overdue_reservations


class Command(BaseCommand):
    help = "Expire overdue slot reservations and release their slots."

    def handle(self, *args, **options):
        count = expire_overdue_reservations()
        self.stdout.write(self.style.SUCCESS(f"Expired {count} overdue reservation(s)."))
