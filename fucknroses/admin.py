from django.contrib import admin
from django.contrib.sites.models import Site
from allauth.socialaccount.models import SocialAccount, SocialToken, SocialApp

# Masquer l'application Sites de l'admin
admin.site.unregister(Site)

# Masquer les applications sociales de l'admin
admin.site.unregister(SocialAccount)
admin.site.unregister(SocialToken)
admin.site.unregister(SocialApp)
