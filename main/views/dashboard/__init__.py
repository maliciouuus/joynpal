from .auth_views import (
    login_view,
    signup_view,
    logout_view,
    custom_signup_view,
    signup_escort_view,
    signup_member_view,
    email_verify,
    email_verification_required,
    verification_sent_view,
    send_confirmation_email_simple,
    resend_confirmation_email,
    password_reset,
    confirm_email_custom,
)

from .profile_views import (
    private_area,
    user_settings,
    agency_profile,
)

from .member_views import (
    my_favorites,
    my_reviews,
    my_fans,
)

from .support_views import (
    support,
    support_ticket,
    ticket_detail,
)

from .chat_views import (
    chat,
)

from .stats_views import (
    my_stats,
)

from .comment_views import (
    comments,
)

from .blacklist_views import (
    client_blacklist,
)

from .wallet_views import (
    my_wallet,
)

__all__ = [
    # Vues d'authentification
    'login_view',
    'signup_view',
    'logout_view',
    'custom_signup_view',
    'signup_escort_view',
    'signup_member_view',
    'email_verify',
    'email_verification_required',
    'verification_sent_view',
    'send_confirmation_email_simple',
    'resend_confirmation_email',
    'password_reset',
    'confirm_email_custom',
    # Vues de profil
    'private_area',
    'user_settings',
    'agency_profile',
    # Vues de membre
    'my_favorites',
    'my_reviews',
    'my_fans',
    # Vues de support
    'support',
    'support_ticket',
    'ticket_detail',
    # Vue de chat
    'chat',
    # Vue de stats
    'my_stats',
    # Vue de commentaires
    'comments',
    # Vue de blacklist
    'client_blacklist',
    # Vue de wallet
    'my_wallet',
]
