from django.core.management.base import BaseCommand
from django.utils import timezone
from bank.models import Client, CreditCard
import random
import uuid

class Command(BaseCommand):
    help = "Generate one CreditCard for each Client without one"

    def handle(self, *args, **options):
        clients = Client.objects.all().iterator()
        created_count = 0
        batch = []

        for client in clients:
            if CreditCard.objects.filter(client=client).exists():
                continue

            account_number = f"ACCT{uuid.uuid4().hex[:12].upper()}"
            pan = ''.join([str(random.randint(0, 9)) for _ in range(16)])
            card_type = random.choice([CreditCard.CARD_TYPE_VISA, CreditCard.CARD_TYPE_MASTERCARD])
            expiry_date = timezone.now().date().replace(year=timezone.now().year + 3)

            card = CreditCard(
                client=client,
                account_number=account_number,
                pan=pan,
                card_type=card_type,
                expiry_date=expiry_date,
                cvv=str(random.randint(100, 999))
            )
            batch.append(card)

            if len(batch) >= 5000:
                CreditCard.objects.bulk_create(batch, ignore_conflicts=True)
                created_count += len(batch)
                self.stdout.write(f"Created {created_count} credit cards...")
                batch = []

        if batch:
            CreditCard.objects.bulk_create(batch, ignore_conflicts=True)
            created_count += len(batch)

        self.stdout.write(self.style.SUCCESS(f"✅ Finished! Created {created_count} credit cards."))
