from django.contrib import admin
from django.utils.html import format_html
from .models import Payment, PaymentMethod, UserWallet, WalletTransaction, BTCPayPayment, CouverturePayment

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ["name", "display_name", "provider", "is_active"]
    list_filter = ["is_active", "provider"]
    search_fields = ["name", "display_name"]
    ordering = ["name"]

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ["order_id", "user", "amount", "currency", "status", "payment_method", "created_at"]
    list_filter = ["status", "payment_method", "currency", "created_at"]
    search_fields = ["order_id", "user__username", "description"]
    raw_id_fields = ["user", "payment_method", "wallet"]
    readonly_fields = ["created_at", "updated_at", "completed_at"]
    
    fieldsets = (
        ("Informations de base", {
            "fields": ("user", "amount", "currency", "status", "payment_method")
        }),
        ("Détails", {
            "fields": ("order_id", "description", "wallet")
        }),
        ("Dates", {
            "fields": ("created_at", "updated_at", "completed_at", "expires_at"),
            "classes": ("collapse",)
        }),
    )

@admin.register(UserWallet)
class UserWalletAdmin(admin.ModelAdmin):
    list_display = ["user", "balance", "created_at", "updated_at"]
    search_fields = ["user__username", "user__email"]
    readonly_fields = ["created_at", "updated_at"]
    ordering = ["-updated_at"]
    list_filter = ["created_at", "updated_at"]
    
    fieldsets = (
        ("Informations utilisateur", {
            "fields": ("user",)
        }),
        ("Solde", {
            "fields": ("balance",)
        }),
        ("Dates", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ["user", "transaction_type", "amount", "status", "provider", "created_at"]
    list_filter = ["transaction_type", "status", "provider", "created_at"]
    search_fields = ["user__username", "description", "provider_payment_id", "order_id"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["user", "wallet"]
    ordering = ["-created_at"]
    
    fieldsets = (
        ("Informations de transaction", {
            "fields": ("user", "wallet", "transaction_type", "amount", "status", "description")
        }),
        ("Détails du paiement", {
            "fields": ("provider", "provider_payment_id", "order_id")
        }),
        ("Dates", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

@admin.register(BTCPayPayment)
class BTCPayPaymentAdmin(admin.ModelAdmin):
    list_display = ["payment", "invoice_id", "btcpay_status", "crypto_amount", "crypto_currency", "created_at"]
    list_filter = ["btcpay_status", "crypto_currency", "created_at"]
    search_fields = ["payment__order_id", "invoice_id", "payment_address", "transaction_hash"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["payment"]
    
    fieldsets = (
        ("Informations de base", {
            "fields": ("payment", "invoice_id", "btcpay_status")
        }),
        ("Détails crypto", {
            "fields": ("crypto_amount", "crypto_currency", "payment_address", "transaction_hash")
        }),
        ("URLs", {
            "fields": ("invoice_url",)
        }),
        ("Montants", {
            "fields": ("actually_paid",)
        }),
        ("Dates", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )

@admin.register(CouverturePayment)
class CouverturePaymentAdmin(admin.ModelAdmin):
    list_display = ["payment", "couverture_payment_id", "couverture_status", "card_type", "created_at"]
    list_filter = ["couverture_status", "card_type", "created_at"]
    search_fields = ["payment__order_id", "couverture_payment_id", "last_four_digits"]
    readonly_fields = ["created_at", "updated_at"]
    raw_id_fields = ["payment"]
    
    fieldsets = (
        ("Informations de base", {
            "fields": ("payment", "couverture_payment_id", "couverture_status")
        }),
        ("Détails carte", {
            "fields": ("card_type", "last_four_digits")
        }),
        ("URLs", {
            "fields": ("payment_url", "external_webhook_url")
        }),
        ("Sécurité", {
            "fields": ("ip_address",)
        }),
        ("Dates", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",)
        }),
    )
