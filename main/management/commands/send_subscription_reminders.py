"""
📧 Management Command - Send Subscription Expiration Reminders
Commande pour envoyer les emails de rappel d'expiration d'abonnement
"""
from django.core.management.base import BaseCommand
from main.services.subscription_email_service import SubscriptionEmailService
import logging

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = '📧 Send subscription expiration reminder emails'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=None,
            help='Send reminders only for subscriptions expiring in X days (default: all reminders)'
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Dry run mode - do not send emails, just show what would be sent'
        )
    
    def handle(self, *args, **options):
        """
        🚀 Envoie les emails de rappel d'expiration
        """
        days = options.get('days')
        dry_run = options.get('dry_run', False)
        
        if dry_run:
            self.stdout.write(self.style.WARNING('🔍 DRY RUN MODE - No emails will be sent'))
        
        if days:
            # Envoyer seulement pour X jours
            self.stdout.write(f'📧 Sending reminders for subscriptions expiring in {days} days...')
            subscriptions = SubscriptionEmailService.get_subscriptions_expiring_soon(days)
            
            count = 0
            for subscription in subscriptions:
                days_remaining = subscription.days_remaining
                if days_remaining == days or (days == 1 and days_remaining <= 1):
                    if not dry_run:
                        if SubscriptionEmailService.send_expiration_reminder(subscription, days_remaining):
                            count += 1
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f'✅ Sent reminder to {subscription.profile.user.email} for {subscription.profile.escort_name} ({days_remaining} days remaining)'
                                )
                            )
                    else:
                        count += 1
                        self.stdout.write(
                            self.style.WARNING(
                                f'🔍 Would send reminder to {subscription.profile.user.email} for {subscription.profile.escort_name} ({days_remaining} days remaining)'
                            )
                        )
            
            self.stdout.write(self.style.SUCCESS(f'✅ Sent {count} reminder email(s)'))
        else:
            # Envoyer tous les rappels
            self.stdout.write('📧 Sending all subscription expiration reminders...')
            
            if dry_run:
                total = 0
                for days_before in SubscriptionEmailService.REMINDER_DAYS:
                    subscriptions = SubscriptionEmailService.get_subscriptions_expiring_soon(days_before)
                    for subscription in subscriptions:
                        days_remaining = subscription.days_remaining
                        if days_remaining == days_before or (days_before == 1 and days_remaining <= 1):
                            total += 1
                            self.stdout.write(
                                self.style.WARNING(
                                    f'🔍 Would send reminder to {subscription.profile.user.email} for {subscription.profile.escort_name} ({days_remaining} days remaining)'
                                )
                            )
                
                self.stdout.write(self.style.WARNING(f'🔍 Would send {total} reminder email(s)'))
            else:
                total_sent = SubscriptionEmailService.send_all_reminders()
                self.stdout.write(self.style.SUCCESS(f'✅ Sent {total_sent} reminder email(s)'))

