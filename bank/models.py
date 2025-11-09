from django.db import models
from django.core.validators import RegexValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import timezone as dt_timezone

import calendar

# --- Existing Client model fix (small __str__ fix) ---
class Client(models.Model):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(
        max_length=10, blank=True, null=True,
        validators=[RegexValidator(regex=r'^\d{10}$',
                                   message='Phone number must be exactly 10 digits.')]
    )
    address = models.TextField(blank=True, null=True)
    codepostal = models.CharField(max_length=10, blank=True, null=True)
    id_number = models.CharField(max_length=20, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


# --- CreditCard model ---
class CreditCard(models.Model):
    CARD_TYPE_VISA = 'VISA'
    CARD_TYPE_MASTERCARD = 'MASTERCARD'
    CARD_TYPE_CHOICES = [
        (CARD_TYPE_VISA, 'Visa'),
        (CARD_TYPE_MASTERCARD, 'MasterCard'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='credit_cards')
    account_number = models.CharField(
        max_length=20,
        unique=True,
        help_text="Internal account identifier (not the PAN)."
    )
    # PAN (Primary Account Number) — if you must store it, validate as 16 digits (Visa/MasterCard)
    pan = models.CharField(
        max_length=16,
        validators=[RegexValidator(regex=r'^\d{16}$', message='Card number must be exactly 16 digits.')],
        help_text='16-digit card number (PAN). Consider storing only token/last4 in production.'
    )
    card_type = models.CharField(max_length=12, choices=CARD_TYPE_CHOICES)
    expiry_date = models.DateField(help_text='Card expiry date (use the last day of the expiry month).')
    # CVV: NOTE — storing CVV is a PCI violation in many contexts. See security notes below.
    cvv = models.CharField(
        max_length=4,
        validators=[RegexValidator(regex=r'^\d{3,4}$', message='Security code must be 3 or 4 digits.')],
        blank=True, null=True,
        help_text='3 or 4 digit security code. Avoid storing CVV in production.'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Credit Card'
        verbose_name_plural = 'Credit Cards'

    def __str__(self):
        # Show masked PAN to avoid leaking full number
        return f"{self.card_type} • **** **** **** {self.last4()} (client: {self.client})"

    def last4(self):
        """Return last 4 digits of the PAN, or empty if not available."""
        if self.pan and len(self.pan) >= 4:
            return self.pan[-4:]
        return ''

    def masked_pan(self):
        """Return a masked representation of the PAN (useful for UI)."""
        last4 = self.last4()
        return f"**** **** **** {last4}" if last4 else "****"

    def clean(self):
        from django.core.exceptions import ValidationError

        if self.expiry_date:
            # Normalize expiry_date to the last moment of that day
            expiry_datetime = timezone.make_aware(
                timezone.datetime(
                    self.expiry_date.year,
                    self.expiry_date.month,
                    self.expiry_date.day,
                    23, 59, 59
                )
            )

            if expiry_datetime < timezone.now():
                raise ValidationError("The expiry date cannot be in the past.")
    def save(self, *args, **kwargs):
            # Optionally ensure pan has no spaces and only digits
            if self.pan:
                self.pan = ''.join(ch for ch in self.pan if ch.isdigit())
            super().save(*args, **kwargs)
