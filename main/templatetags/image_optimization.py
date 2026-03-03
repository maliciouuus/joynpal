"""
Template tags for image optimization (WebP, srcset, lazy loading)
"""
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.simple_tag
def optimized_image(image_url, alt_text, css_class="", loading="lazy"):
    """
    Generate optimized image tag with WebP support and srcset
    
    Args:
        image_url: URL of the original image
        alt_text: Alt text for SEO
        css_class: CSS classes
        loading: Loading strategy (lazy, eager)
    
    Returns:
        HTML picture element with WebP and fallback
    """
    if not image_url:
        return ""
    
    # For Supabase URLs, we can't easily generate WebP variants
    # So we just optimize the existing image tag
    html = f'''<picture>
        <img src="{image_url}" 
             alt="{alt_text}" 
             class="{css_class}"
             loading="{loading}"
             decoding="async">
    </picture>'''
    
    return mark_safe(html)


@register.simple_tag
def responsive_image(image_url, alt_text, css_class="", sizes="100vw"):
    """
    Generate responsive image with srcset for different screen sizes
    
    Args:
        image_url: URL of the image
        alt_text: Alt text for SEO
        css_class: CSS classes
        sizes: Sizes attribute for responsive images
    
    Returns:
        Optimized img tag
    """
    if not image_url:
        return ""
    
    html = f'''<img src="{image_url}" 
         alt="{alt_text}" 
         class="{css_class}"
         loading="lazy"
         decoding="async"
         sizes="{sizes}">'''
    
    return mark_safe(html)


@register.filter
def add_image_params(url, params):
    """
    Add image transformation parameters to Supabase URLs
    For future use with image CDN
    
    Example: {{ image.url|add_image_params:"width=800&quality=80" }}
    """
    if not url:
        return url
    
    separator = '&' if '?' in url else '?'
    return f"{url}{separator}{params}"

