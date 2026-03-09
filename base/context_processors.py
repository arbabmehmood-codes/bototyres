from .models import FooterInfo


def footer_info(request):
    """Add footer_info to all template contexts"""
    return {'footer_info': FooterInfo.get_singleton()}


def header_cart_count(request):
    """Add safe cart count for header (works for anonymous and logged-in users)"""
    try:
        from cart.utils import get_cart_for_user
        cart_data = get_cart_for_user(request)
        count = cart_data.get('total_items', 0) or 0
    except Exception:
        count = 0
    return {'header_cart_count': count}
