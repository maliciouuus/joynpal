# Imports depuis les vues réorganisées
from .escorts.escort_list_views import list_escorts, list_escorts_district, trending_escorts_list
from .escorts.escort_category_views import (
    girls_list,
    boys_list,
    trans_list,
    pornstars_list
)
from .user.escort_management_views import (
    manage_profiles,
    create_profile,
    edit_profile,
    delete_profile,
)
from .core.index import index
from .core.age_verification import age_verification
from .core.agency_views import agencies_list, agency_detail
from .core.static_views import (
    faq,
    privacy_policy,
    terms_of_service,
    human_trafficking_report,
    dispute_abuse,
    cookie_policy,
    banner,
)
from .core.video_views import video_gallery, video_player, video_api, toggle_video_like
from .review_views import all_reviews
from .dashboard.comment_views import *
from .dashboard.stats_views import *

# Définir explicitement ce qui est exporté
__all__ = [
    'index',
    'manage_profiles',
    'create_profile',
    'edit_profile',
    'delete_profile',
    'age_verification',
    'list_escorts',
    'list_escorts_district',
    'girls_list',
    'boys_list',
    'trans_list',
    'pornstars_list',
    'trending_escorts_list',
    'agencies_list',
    'agency_detail',
    'all_reviews',
    'video_gallery',
    'video_player',
    'video_api',
    'toggle_video_like',
    'faq',
    'privacy_policy',
    'terms_of_service',
    'human_trafficking_report',
    'dispute_abuse',
    'cookie_policy',
    'banner',
]