from django import template

register = template.Library()


@register.filter
def format_pkr(value):
    """Format price as '12,000 PKR' (number PKR) instead of 'Rs 12,000'"""
    if value is None:
        return ''
    try:
        num = float(value)
        return f'{num:,.2f} PKR'
    except (ValueError, TypeError):
        return str(value)
