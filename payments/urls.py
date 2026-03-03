from django.urls import path
from . import views
from .webhooks import btcpay_webhook, couverture_webhook

app_name = "payments"

urlpatterns = [
    # Vue principale
    path("private-area/my-wallet/", views.my_wallet, name="my_wallet"),
    path("private-area/my-wallet/russian-payment/", views.russian_payment_instructions, name="russian_payment_instructions"),
    
    # Roses (crédits)
    path("private-area/rose-wallet/", views.rose_wallet, name="rose_wallet"),
    path("private-area/verification-and-payout/", views.verification_and_payout, name="verification_and_payout"),
    path("private-area/account-verification/", views.verification_and_payout, name="account_verification"),  # Redirect pour compatibilité
    path("private-area/payout-account/", views.verification_and_payout, name="payout_account"),  # Redirect pour compatibilité
    path("private-area/request-withdrawal/", views.request_withdrawal, name="request_withdrawal"),
    path("private-area/clients-tracking/", views.clients_tracking, name="clients_tracking"),
    
    # API pour envoi rapide de roses
    path("api/quick-send-roses/", views.quick_send_roses, name="quick_send_roses"),
    
    # Liens de paiement
    path("api/create-payment-link/", views.create_payment_link, name="create_payment_link"),
    path("pay/<str:link_id>/", views.payment_link_page, name="payment_link_page"),
    
    # Webhooks
    path("webhooks/btcpay/", btcpay_webhook, name="btcpay_webhook"),
    path("webhooks/couverture/", couverture_webhook, name="couverture_webhook"),
]
