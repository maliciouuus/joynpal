"""
Vues pour les pages escorts (list, detail, category, search)
"""
from .escort_list_views import list_escorts, list_escorts_district, trending_escorts_list
from .escort_category_views import girls_list, boys_list, trans_list, pornstars_list
# ⚠️ escort_detail_views supprimé - Les vues redirigent vers la liste
# from .escort_detail_views import escort_detail, add_review
from .search_views import advanced_search, autocomplete_search

__all__ = [
    'list_escorts',
    'list_escorts_district',
    'trending_escorts_list',
    'girls_list',
    'boys_list',
    'trans_list',
    'pornstars_list',
    # 'escort_detail',  # ⚠️ Supprimé - Utiliser unicorn_escort_detail
    # 'add_review',  # ⚠️ Supprimé - Utiliser submit_unicorn_review
    'advanced_search',
    'autocomplete_search',
]

