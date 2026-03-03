"""
Vues pour les pages core (index, static, video, agency)
"""
from .index import index
from .age_verification import age_verification
from .static_views import (
    faq,
    privacy_policy,
    terms_of_service,
    human_trafficking_report,
    dispute_abuse,
    cookie_policy,
    banner,
)
from .video_views import video_gallery, video_player, video_api, toggle_video_like
from .agency_views import agencies_list, agency_detail
from .core_views import *

__all__ = [
    'index',
    'age_verification',
    'faq',
    'privacy_policy',
    'terms_of_service',
    'human_trafficking_report',
    'dispute_abuse',
    'cookie_policy',
    'banner',
    'video_gallery',
    'video_player',
    'video_api',
    'toggle_video_like',
    'agencies_list',
    'agency_detail',
]

