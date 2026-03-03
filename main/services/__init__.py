"""
Services centralisés pour le projet
"""
# Imports conditionnels pour éviter les erreurs si un service n'existe pas
try:
    from .supabase_storage import SupabaseStorageService, supabase_storage
except ImportError:
    SupabaseStorageService = None
    supabase_storage = None

try:
    from .supabase_s3_optimized import SupabaseS3OptimizedService, get_supabase_s3_optimized
except ImportError:
    SupabaseS3OptimizedService = None
    get_supabase_s3_optimized = None

try:
    from .media_processor import MediaProcessor
except ImportError:
    MediaProcessor = None

try:
    from .media_service import SupabaseMediaService, media_service
except ImportError:
    SupabaseMediaService = None
    media_service = None

try:
    from .media_optimizer import MediaOptimizer
except ImportError:
    MediaOptimizer = None

try:
    from .watermark_service import WatermarkService
except ImportError:
    WatermarkService = None

try:
    from .affiliate_service import AffiliateService
except ImportError:
    AffiliateService = None

try:
    from .agency_storage import AgencyStorageService
except ImportError:
    AgencyStorageService = None


try:
    from .subscription_service import ProfileSubscriptionService
except ImportError:
    ProfileSubscriptionService = None

try:
    from .translation_service import TranslationService
except ImportError:
    TranslationService = None

try:
    from .verification_service import VerificationService
except ImportError:
    VerificationService = None

try:
    from .filter_service import UnicornFilterService, filter_service
except ImportError:
    UnicornFilterService = None
    filter_service = None


__all__ = [
    'SupabaseStorageService',
    'supabase_storage',
    'SupabaseS3OptimizedService',
    'get_supabase_s3_optimized',
    'MediaProcessor',
    'SupabaseMediaService',
    'media_service',
    'MediaOptimizer',
    'WatermarkService',
    'AffiliateService',
    'AgencyStorageService',
    'ProfileSubscriptionService',
       'TranslationService',
       'VerificationService',
       'UnicornFilterService',
       'filter_service',
   ]

