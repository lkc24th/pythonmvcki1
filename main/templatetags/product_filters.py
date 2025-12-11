from django import template
import os

register = template.Library()

@register.filter
def product_image_url(image_path):
    """
    Convert database image path to static URL.
    E.g., 'MySite\\main\\assets\\img\\file.jpg' -> '/static/img/file.jpg'
    """
    if not image_path:
        return '/static/img/book-placeholder.png'
    
    # Extract just the filename from the path
    filename = os.path.basename(str(image_path).replace('\\', '/'))
    
    # Return static URL
    return f'/static/img/{filename}'
