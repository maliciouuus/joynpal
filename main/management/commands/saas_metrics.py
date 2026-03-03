"""
📊 Management Command - SAAS Metrics
Commande pour afficher les métriques SAAS
"""
from django.core.management.base import BaseCommand
from main.services.saas_service import SAASService
import json


class Command(BaseCommand):
    help = '📊 Display SAAS metrics'
    
    def add_arguments(self, parser):
        parser.add_argument(
            '--format',
            type=str,
            default='table',
            choices=['table', 'json'],
            help='Output format (table or json)'
        )
    
    def handle(self, *args, **options):
        """
        🚀 Affiche les métriques SAAS
        """
        output_format = options.get('format', 'table')
        
        metrics = SAASService.get_saas_metrics()
        
        if output_format == 'json':
            self.stdout.write(json.dumps(metrics, indent=2))
        else:
            # Affichage en tableau
            self.stdout.write(self.style.SUCCESS('\n📊 SAAS METRICS\n'))
            self.stdout.write('=' * 50)
            
            self.stdout.write(f'\n💰 MRR (Monthly Recurring Revenue): ${metrics["mrr"]:,.2f}')
            self.stdout.write(f'💰 LTV (Lifetime Value): ${metrics["ltv"]:,.2f}')
            self.stdout.write(f'💰 CAC (Customer Acquisition Cost): ${metrics["cac"]:,.2f}')
            self.stdout.write(f'📈 LTV/CAC Ratio: {metrics["ltv_cac_ratio"]:.2f}')
            
            self.stdout.write(f'\n📊 Active Subscriptions: {metrics["active_subscriptions"]}')
            self.stdout.write(f'📉 Churn Rate: {metrics["churn_rate"]}%')
            self.stdout.write(f'📈 Retention Rate: {metrics["retention_rate"]}%')
            
            revenue_stats = metrics['revenue_stats']
            self.stdout.write(f'\n💰 Total Revenue (Last 30 Days): ${revenue_stats["total_revenue"]:,.2f}')
            self.stdout.write(f'👥 Total Profiles: {revenue_stats["total_profiles"]}')
            self.stdout.write(f'✅ Subscribed Profiles: {revenue_stats["subscribed_profiles"]}')
            self.stdout.write(f'📈 Conversion Rate: {revenue_stats["conversion_rate"]}%')
            self.stdout.write(f'⏰ Expiring Soon (7 days): {revenue_stats["expiring_soon"]}')
            
            self.stdout.write('\n' + '=' * 50)

