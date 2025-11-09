# yourapp/management/commands/generate_clients.py

from django.core.management.base import BaseCommand
from django.db import transaction
from faker import Faker
from random import randint, choice
import uuid

from bank.models import Client  # <- replace 'yourapp' with your app name

class Command(BaseCommand):
    help = "Generate synthetic Client records (use --count to set how many)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--count", type=int, default=10000,
            help="Total number of Client records to create (default 10000)."
        )
        parser.add_argument(
            "--batch-size", type=int, default=5000,
            help="How many records to bulk_create per DB insert (default 5000)."
        )
        parser.add_argument(
            "--locale", type=str, default="en_CA",
            help="Faker locale (default en_CA). Use 'fr_CA' if you prefer French-style names/addresses."
        )
        parser.add_argument(
            "--allow-blank-phone", action="store_true",
            help="Allow some phone_number values to be blank (useful if your model allows blank=True)."
        )

    def handle(self, *args, **options):
        total = options["count"]
        batch_size = options["batch_size"]
        locale = options["locale"]
        allow_blank_phone = options["allow_blank_phone"]

        fake = Faker(locale)
        Faker.seed(0)

        self.stdout.write(self.style.NOTICE(f"Starting generation of {total} Client records..."))
        created = 0
        global_index = 0  # deterministic unique suffix for email/id

        # Helper to make a 10-digit phone string
        def make_phone():
            # keep it as a string of digits (no formatting)
            return fake.numerify(text="##########")

        # Generate in batches to avoid memory/DB overload
        while created < total:
            to_create = min(batch_size, total - created)
            objs = []

            for i in range(to_create):
                global_index += 1

                first = fake.first_name()
                last = fake.last_name()

                # deterministic unique email and id_number using a sequence avoids heavy uniqueness checks
                email = f"user{global_index}@example.com"
                id_number = f"{uuid.uuid4().hex[:20]}_{global_index}"  # ensure uniqueness and keep within 20+ chars if needed

                # phone: optionally leave blank for some rows if user allowed
                if allow_blank_phone and randint(1, 10) <= 2:  # ~20% blanks
                    phone = None
                else:
                    phone = make_phone()  # exactly 10 digits

                address = fake.address()
                # codepostal / postal code - length up to 10
                codepostal = fake.postcode()

                obj = Client(
                    first_name=first[:30],
                    last_name=last[:30],
                    email=email[:254],   # EmailField default max length usually 254
                    phone_number=phone,
                    address=address,
                    codepostal=str(codepostal)[:10],
                    id_number=str(id_number)[:20],  # ensure within your max_length=20
                )
                objs.append(obj)

            # Use transaction for a batch insert
            with transaction.atomic():
                Client.objects.bulk_create(objs, batch_size=len(objs))

            created += len(objs)
            self.stdout.write(self.style.SUCCESS(f"Created {created}/{total}"))

        self.stdout.write(self.style.SUCCESS(f"Finished creating {total} Client records."))
