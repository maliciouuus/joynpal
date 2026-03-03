from django.core.management.base import BaseCommand
from main.models import SubscriptionPlan


class Command(BaseCommand):
    help = "Initialize subscription plans"

    def handle(self, *args, **kwargs):
        # Delete existing plans
        SubscriptionPlan.objects.all().delete()

        # Create the 3 plans
        SubscriptionPlan.objects.create(
            name="Basic",
            plan_type="BASIC",
            monthly_price=99.00,
            yearly_price=799.00,
            currency="USD",
        )

        SubscriptionPlan.objects.create(
            name="Premium",
            plan_type="PREMIUM",
            monthly_price=199.00,
            yearly_price=1599.00,
            currency="USD",
        )

        SubscriptionPlan.objects.create(
            name="VIP",
            plan_type="VIP",
            monthly_price=399.00,
            yearly_price=2999.00,
            currency="USD",
        )

        self.stdout.write(
            self.style.SUCCESS("Successfully initialized subscription plans")
        )
