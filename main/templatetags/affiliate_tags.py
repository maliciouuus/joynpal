from django import template
from urllib.parse import urlparse, parse_qs, urlencode

register = template.Library()


@register.simple_tag(takes_context=True)
def add_ref_code(context, url):
    """Ajoute automatiquement le code ref à n'importe quelle URL"""
    request = context.get("request")
    if not request:
        return url

    # Récupérer le code ref depuis la session ou le cookie
    ref_code = request.session.get("affiliate_code") or request.COOKIES.get(
        "affiliate_ref"
    )
    if not ref_code:
        return url

    # Parser l'URL
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    # Ajouter le ref code
    params["ref"] = [ref_code]

    # Reconstruire l'URL
    new_query = urlencode(params, doseq=True)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}?{new_query}"


@register.simple_tag(takes_context=True)
def get_ref_code(context):
    """Récupère le code ref actuel"""
    request = context.get("request")
    if not request:
        return None

    return request.session.get("affiliate_code") or request.COOKIES.get("affiliate_ref")


@register.simple_tag(takes_context=True)
def has_ref_code(context):
    """Vérifie si un code ref existe"""
    request = context.get("request")
    if not request:
        return False

    return bool(
        request.session.get("affiliate_code") or request.COOKIES.get("affiliate_ref")
    )
