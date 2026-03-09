"""
Cart utility functions for handling both session-based (anonymous) and database-based (logged-in) carts
"""
from decimal import Decimal
from django.contrib.auth import get_user_model
from .models import Cart, CartItem
from products.models import Tyre, ServiceZone

User = get_user_model()


def get_session_cart(request):
    """Get cart items from session for anonymous users"""
    return request.session.get('cart', {})


def set_session_cart(request, cart_data):
    """Set cart items in session for anonymous users"""
    request.session['cart'] = cart_data
    request.session.modified = True


def add_to_session_cart(request, tyre_id, quantity, include_fitting, fitting_zone_id=None, fitting_location_other=''):
    """Add item to session cart"""
    cart = get_session_cart(request)
    key = f"{tyre_id}_{'fitting' if include_fitting else 'no_fitting'}"
    
    if key in cart:
        cart[key]['quantity'] += quantity
    else:
        cart[key] = {
            'tyre_id': tyre_id,
            'quantity': quantity,
            'include_fitting': include_fitting
        }
    
    if include_fitting:
        cart[key]['fitting_zone_id'] = fitting_zone_id
        cart[key]['fitting_location_other'] = (fitting_location_other or '')[:500]
    else:
        cart[key]['fitting_zone_id'] = None
        cart[key]['fitting_location_other'] = ''
    
    set_session_cart(request, cart)
    return cart


def remove_from_session_cart(request, key):
    """Remove item from session cart"""
    cart = get_session_cart(request)
    if key in cart:
        del cart[key]
        set_session_cart(request, cart)
    return cart


def update_session_cart_item(request, key, quantity):
    """Update quantity of item in session cart"""
    cart = get_session_cart(request)
    if key in cart:
        cart[key]['quantity'] = max(1, quantity)
        set_session_cart(request, cart)
    return cart


def update_fitting_location_for_cart(request, fitting_zone_id=None, fitting_location_other='', add_fitting_to_all=False):
    """Update fitting zone/location for fitting items, or add fitting to all items when add_fitting_to_all=True"""
    if not fitting_zone_id:
        return
    try:
        fitting_zone = ServiceZone.objects.get(id=fitting_zone_id, is_active=True)
    except (ServiceZone.DoesNotExist, ValueError, TypeError):
        return
    loc_other = (fitting_location_other or '')[:500] if fitting_zone.slug == 'other' else ''

    if request.user.is_authenticated:
        cart = Cart.objects.filter(user=request.user).first()
        if not cart:
            return
        if add_fitting_to_all:
            # Convert all no-fitting items to include fitting
            for item in list(cart.items.filter(include_fitting=False)):
                tyre = item.tyre
                qty = item.quantity
                existing_fitting = CartItem.objects.filter(
                    cart=cart, tyre=tyre, include_fitting=True
                ).first()
                item.delete()
                if existing_fitting:
                    existing_fitting.quantity += qty
                    existing_fitting.fitting_zone = fitting_zone
                    existing_fitting.fitting_location_other = loc_other
                    existing_fitting.save()
                else:
                    CartItem.objects.create(
                        cart=cart, tyre=tyre, quantity=qty,
                        include_fitting=True, fitting_zone=fitting_zone,
                        fitting_location_other=loc_other
                    )
        else:
            cart.items.filter(include_fitting=True).update(fitting_zone=fitting_zone, fitting_location_other=loc_other)
    else:
        cart = get_session_cart(request)
        if add_fitting_to_all:
            new_cart = {}
            for key, item_data in cart.items():
                if not item_data.get('include_fitting'):
                    tyre_id = item_data['tyre_id']
                    new_key = f"{tyre_id}_fitting"
                    if new_key in new_cart:
                        new_cart[new_key]['quantity'] += item_data['quantity']
                    else:
                        new_cart[new_key] = {
                            'tyre_id': tyre_id,
                            'quantity': item_data['quantity'],
                            'include_fitting': True,
                            'fitting_zone_id': fitting_zone_id,
                            'fitting_location_other': loc_other,
                        }
                else:
                    item_data['fitting_zone_id'] = fitting_zone_id
                    item_data['fitting_location_other'] = loc_other
                    new_cart[key] = item_data
            set_session_cart(request, new_cart)
        else:
            for key, item_data in cart.items():
                if item_data.get('include_fitting'):
                    item_data['fitting_zone_id'] = fitting_zone_id
                    item_data['fitting_location_other'] = loc_other
            set_session_cart(request, cart)


def get_session_cart_data(request):
    """Get formatted cart data from session with tyre objects"""
    cart = get_session_cart(request)
    cart_items = []
    total_items = 0
    total_price = Decimal('0.00')
    
    for key, item_data in cart.items():
        try:
            tyre = Tyre.objects.get(id=item_data['tyre_id'], is_active=True)
            quantity = item_data['quantity']
            include_fitting = item_data['include_fitting']
            
            item_total = Decimal(str(tyre.get_price_for_quantity(quantity)))
            fitting_zone = None
            fitting_location_other = item_data.get('fitting_location_other', '')
            
            if include_fitting:
                zone_id = item_data.get('fitting_zone_id')
                if zone_id:
                    try:
                        fitting_zone = ServiceZone.objects.get(id=zone_id, is_active=True)
                    except (ServiceZone.DoesNotExist, ValueError, TypeError):
                        pass
            
            # Fitting is fixed per order - no per-item fitting
            unit_price = item_total / quantity
            
            cart_items.append({
                'key': key,
                'tyre': tyre,
                'quantity': quantity,
                'include_fitting': include_fitting,
                'fitting_zone': fitting_zone,
                'fitting_location_other': fitting_location_other,
                'item_total': item_total,
                'fitting_price': Decimal('0.00'),
                'item_total_with_fitting': item_total,
                'unit_price': unit_price,
            })
            
            total_items += quantity
            total_price += item_total
        except Tyre.DoesNotExist:
            # Remove invalid items
            remove_from_session_cart(request, key)
    
    # Fixed fitting fee - once per order when any item has fitting
    fitting_fee = Decimal('0.00')
    for item in cart_items:
        if item['include_fitting'] and item.get('fitting_zone'):
            fitting_fee = item['fitting_zone'].fixed_price
            break
        elif item['include_fitting']:
            fitting_fee = item['tyre'].fitting_price
            break
    
    return {
        'cart_items': cart_items,
        'total_items': total_items,
        'total_price': total_price,
        'total_price_with_fitting': total_price + fitting_fee,
    }


def migrate_session_cart_to_user(request, user):
    """Migrate session cart to user's database cart after login"""
    session_cart = get_session_cart(request)
    
    if not session_cart:
        return
    
    # Get or create user's cart
    cart, created = Cart.objects.get_or_create(user=user)
    
    # Migrate each item from session to database
    for key, item_data in session_cart.items():
        try:
            tyre = Tyre.objects.get(id=item_data['tyre_id'], is_active=True)
            quantity = item_data['quantity']
            include_fitting = item_data['include_fitting']
            fitting_zone = None
            fitting_location_other = item_data.get('fitting_location_other', '')
            
            zone_id = item_data.get('fitting_zone_id')
            if zone_id and include_fitting:
                try:
                    fitting_zone = ServiceZone.objects.get(id=zone_id, is_active=True)
                except (ServiceZone.DoesNotExist, ValueError, TypeError):
                    pass
            
            # Check if item already exists with same fitting option
            cart_item, item_created = CartItem.objects.get_or_create(
                cart=cart,
                tyre=tyre,
                include_fitting=include_fitting,
                defaults={
                    'quantity': quantity,
                    'fitting_zone': fitting_zone,
                    'fitting_location_other': fitting_location_other[:500] if (fitting_zone and fitting_zone.slug == 'other') else '',
                }
            )
            
            if not item_created:
                # Item exists, add to existing quantity and update zone
                cart_item.quantity += quantity
                cart_item.fitting_zone = fitting_zone
                cart_item.fitting_location_other = fitting_location_other[:500] if (fitting_zone and fitting_zone.slug == 'other') else ''
                cart_item.save()
        except Tyre.DoesNotExist:
            # Skip invalid items
            continue
    
    # Clear session cart after migration
    if 'cart' in request.session:
        del request.session['cart']
        request.session.modified = True


def get_cart_for_user(request):
    """Get cart for user (database if logged in, session if anonymous)"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
        return {
            'type': 'database',
            'cart': cart,
            'cart_items': cart.items.all(),
            'total_items': cart.get_total_items(),
            'total_price': cart.get_total_price(),
            'total_price_with_fitting': cart.get_total_price_with_fitting(),
        }
    else:
        session_data = get_session_cart_data(request)
        return {
            'type': 'session',
            'cart': None,
            'cart_items': session_data['cart_items'],
            'total_items': session_data['total_items'],
            'total_price': session_data['total_price'],
            'total_price_with_fitting': session_data['total_price_with_fitting'],
        }

