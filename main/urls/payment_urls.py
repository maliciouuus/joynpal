from django.urls import path
from django.views.generic import TemplateView

# URLs liées aux paiements
urlpatterns = [
    # Page des plans
    path('plans/', TemplateView.as_view(template_name='private_area/buy_subscription.html'), name='subscription_plans'),
]