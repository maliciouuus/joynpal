from .user_profile import UserProfile
from .country import Country
from .city import City
from .district import District
# ⚠️ EscortProfile n'existe plus - Utiliser UnicornEscortProfile à la place
# from .escort_profile import EscortProfile
from .unicorn.base import UnicornEscortProfile
from .unicorn.contact import UnicornContactInfo
from .unicorn.services import UnicornServices
from .unicorn.pricing import UnicornPricing
from .unicorn.availability import UnicornAvailability
from .unicorn.location import UnicornLocation
from .unicorn.media import UnicornMedia
from .unicorn.languages import UnicornLanguages
from .unicorn.creator import UnicornCreator
from .unicorn.subscription import UnicornSubscription
from .unicorn.reviews import UnicornReview
from .unicorn.favorites import UnicornFavorite
from .member_profile import MemberProfile
from .agency_profile import AgencyProfile
from .blacklist import BlacklistedClient
from .subscriptions import SubscriptionPlan
from .affiliate import AffiliateTracking, AffiliateConversion
# from .moderation import ProfileChangeRequest, ModerationLog  # ⚠️ REMOVED 9 Nov 2025
from .report import ProfileReport
from .chat import (
    ChatConversation,
    ChatMessage,
    ChatDeal,
    ChatController,
    ChatGift,
)

__all__ = [
    'UserProfile',
    'Country',
    'City',
    'District',
    # 'EscortProfile',  # ⚠️ N'existe plus - Utiliser UnicornEscortProfile
    'UnicornEscortProfile',
    'UnicornContactInfo',
    'UnicornServices',
    'UnicornPricing',
    'UnicornAvailability',
    'UnicornLocation',
    'UnicornMedia',
    'UnicornLanguages',
    'UnicornCreator',
    'UnicornSubscription',
    'UnicornReview',
    'UnicornFavorite',
    'MemberProfile',
    'AgencyProfile',
    'BlacklistedClient',
    'SubscriptionPlan',
    'AffiliateTracking',
    'AffiliateConversion',
    # 'ProfileChangeRequest',  # ⚠️ REMOVED 9 Nov 2025
    'ProfileReport',
    # 'ModerationLog',  # ⚠️ REMOVED 9 Nov 2025
    'ChatConversation',
    'ChatMessage',
    'ChatDeal',
    'ChatController',
    'ChatGift',
]