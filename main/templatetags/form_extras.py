"""
Filtres personnalisés pour les formulaires Django
"""
from django import template

register = template.Library()

@register.filter(name='add_class')
def add_class(field, css_class):
    """
    Ajoute une classe CSS à un champ de formulaire
    Usage: {{ form.field|add_class:"modern-input" }}
    """
    if hasattr(field, 'as_widget'):
        return field.as_widget(attrs={'class': css_class})
    else:
        # Si c'est une string ou autre, retourner tel quel
        return field

@register.filter(name='add_placeholder')
def add_placeholder(field, placeholder):
    """
    Ajoute un placeholder à un champ de formulaire
    Usage: {{ form.field|add_placeholder:"Enter your name..." }}
    """
    return field.as_widget(attrs={'placeholder': placeholder})

@register.filter(name='add_classes')
def add_classes(field, css_classes):
    """
    Ajoute plusieurs classes CSS à un champ de formulaire
    Usage: {{ form.field|add_classes:"modern-input modern-select" }}
    """
    return field.as_widget(attrs={'class': css_classes})

@register.filter(name='add_attrs')
def add_attrs(field, attrs_string):
    """
    Ajoute plusieurs attributs à un champ de formulaire
    Usage: {{ form.field|add_attrs:"class:modern-input,placeholder:Enter text" }}
    """
    attrs = {}
    for attr_pair in attrs_string.split(','):
        if ':' in attr_pair:
            key, value = attr_pair.split(':', 1)
            attrs[key.strip()] = value.strip()
    
    return field.as_widget(attrs=attrs)

@register.filter(name='getlist')
def getlist(querydict, key):
    """
    Récupère une liste de valeurs depuis un QueryDict (request.GET ou request.POST)
    Usage: {{ request.GET|getlist:"languages" }}
    """
    if hasattr(querydict, 'getlist'):
        return querydict.getlist(key)
    return []

@register.filter(name='in_list')
def in_list(value, list_):
    """
    Vérifie si une valeur est dans une liste
    Usage: {{ value|in_list:my_list }}
    """
    if list_ is None:
        return False
    return value in list_
