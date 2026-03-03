from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
import json
import logging
from ..services.payment_factory import PaymentServiceFactory

logger = logging.getLogger(__name__)

@csrf_exempt
@require_http_methods(["POST"])
def btcpay_webhook(request):
    """Webhook pour recevoir les notifications BTCPay"""
    try:
        # Vérifier la signature
        signature = request.headers.get("BTCPay-Sig")
        if not signature:
            logger.error("❌ BTCPay Webhook - Missing signature")
            return JsonResponse({"error": "Missing signature"}, status=400)
        
        # ✅ Vérifier la signature avec BTCPAY_WEBHOOK_SECRET
        import hmac
        import hashlib
        from django.conf import settings
        
        webhook_secret = getattr(settings, 'BTCPAY_WEBHOOK_SECRET', None)
        if webhook_secret:
            # Calculer la signature attendue (HMAC-SHA256)
            expected_sig = hmac.new(
                webhook_secret.encode('utf-8'),
                request.body,
                hashlib.sha256
            ).hexdigest()
            
            # Comparer les signatures (timing-safe)
            if not hmac.compare_digest(signature, f"sha256={expected_sig}"):
                logger.error(f"❌ BTCPay Webhook - Invalid signature")
                logger.debug(f"Expected: sha256={expected_sig}, Got: {signature}")
                return JsonResponse({"error": "Invalid signature"}, status=403)
            
            logger.info("✅ BTCPay Webhook - Signature verified")
        else:
            logger.warning("⚠️ BTCPay Webhook - No secret configured, skipping signature verification")
        
        # Parser les données
        data = json.loads(request.body)
        logger.info(f"📥 BTCPay Webhook - Received: {json.dumps(data, indent=2)}")
        
        # Traiter le webhook
        factory = PaymentServiceFactory()
        success = factory.process_webhook("btcpay", data)
        
        if success:
            logger.info("✅ BTCPay Webhook - Processed successfully")
            return JsonResponse({"status": "success"})
        else:
            logger.error("❌ BTCPay Webhook - Processing failed")
            return JsonResponse({"status": "error"}, status=500)
            
    except Exception as e:
        logger.error(f"❌ BTCPay Webhook - Error: {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def couverture_webhook(request):
    """Webhook pour recevoir les notifications Couverture"""
    try:
        if request.method == "GET":
            # Webhook GET pour confirmation
            payment_id = request.GET.get("payment_id")
            status = request.GET.get("status")
            
            if not payment_id:
                logger.warning("❌ Couverture webhook: No payment ID")
                return JsonResponse({"error": "No payment ID"}, status=400)
            
            logger.info(f"📥 Couverture Webhook GET - Payment: {payment_id}, Status: {status}")
            
        else:
            # Webhook POST pour notifications
            data = json.loads(request.body)
            logger.info(f"📥 Couverture Webhook POST - Received: {json.dumps(data, indent=2)}")
            
            # Traiter le webhook
            factory = PaymentServiceFactory()
            success = factory.process_webhook("couverture", data)
            
            if success:
                logger.info("✅ Pixcorn Webhook - Processed successfully")
                # Pixcorn doc: Return 200 OK immediately, then process asynchronously
                from django.http import HttpResponse
                return HttpResponse(status=200)
            else:
                logger.error("❌ Pixcorn Webhook - Processing failed")
                from django.http import HttpResponse
                return HttpResponse(status=500)
        
        from django.http import HttpResponse
        return HttpResponse(status=200)
        
    except Exception as e:
        logger.error(f"❌ Pixcorn Webhook - Error: {str(e)}")
        from django.http import HttpResponse
        return HttpResponse(status=500)
