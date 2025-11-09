import random
import uuid
from datetime import date, timedelta
from django.core.management.base import BaseCommand
from django.db import transaction, models
from bank.models import Client, CreditCard

class Command(BaseCommand):
    help = "Add random credit cards for 100,000 random clients (one new card each)."

    def add_arguments(self, parser):
        parser.add_argument('--new-cards', type=int, default=100000,
                            help='Number of new credit cards to create (default: 100000)')
        parser.add_argument('--batch-size', type=int, default=5000,
                            help='Number of cards to insert per batch (default: 5000)')

    def handle(self, *args, **options):
        NEW_CARDS = options['new_cards']
        BATCH_SIZE = options['batch_size']

        total_clients = Client.objects.count()
        self.stdout.write(f"Total clients in DB: {total_clients}")

        if total_clients < NEW_CARDS:
            self.stdout.write(self.style.ERROR("Not enough clients to assign new cards."))
            return

        # Randomly pick clients
        random_client_ids = list(
            Client.objects.values_list('id', flat=True).order_by('?')[:NEW_CARDS]
        )
        self.stdout.write(f"Randomly selected {len(random_client_ids)} client IDs.")

        # Check existing card counts to avoid giving >2 cards per client
        clients_with_cards = {
            c['client']: c['count']
            for c in CreditCard.objects.values('client')
            .annotate(count=models.Count('id'))
        }

        valid_client_ids = [
            cid for cid in random_client_ids if clients_with_cards.get(cid, 0) < 2
        ]
        self.stdout.write(
            f"Clients that will receive a new card (after skipping those with >=2): {len(valid_client_ids)}"
        )

        # Generate and bulk insert cards
        new_cards = []
        pan_prefix = "689251"  # Example BIN prefix

        for i, client_id in enumerate(valid_client_ids, start=1):
            account_number = f"ACC{random.randint(10**15, 10**16 - 1)}"  # 19 chars max
            pan = f"{pan_prefix}{random.randint(10**9, 10**10 - 1)}"[:16]  # Always 16 digits
            expiry_date = date.today().replace(year=date.today().year + random.randint(3, 6))
            card_type = random.choice([CreditCard.CARD_TYPE_VISA, CreditCard.CARD_TYPE_MASTERCARD])

            card = CreditCard(
                client_id=client_id,
                account_number=account_number,
                pan=pan,
                card_type=card_type,
                expiry_date=expiry_date,
                cvv=str(random.randint(100, 999))
            )
            new_cards.append(card)

            # Bulk insert every batch
            if i % BATCH_SIZE == 0 or i == len(valid_client_ids):
                with transaction.atomic():
                    CreditCard.objects.bulk_create(new_cards, batch_size=BATCH_SIZE)
                self.stdout.write(f"Inserted {i} cards so far...")
                new_cards = []

        self.stdout.write(self.style.SUCCESS(f"✅ Successfully created {len(valid_client_ids)} new credit cards."))
