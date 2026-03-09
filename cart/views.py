from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_http_methods
from django.contrib import messages
from .models import Cart, CartItem
from .forms import CheckoutForm
from .utils import (
    get_cart_for_user,
    add_to_session_cart,
    remove_from_session_cart,
    update_session_cart_item,
    get_session_cart_data,
    migrate_session_cart_to_user,
    update_fitting_location_for_cart,
)
from products.models import Tyre, ServiceZone
from users.models import UserProfile


def cart_view(request):
    """Display the cart (works for both anonymous and logged-in users)"""
    cart_data = get_cart_for_user(request)
    
    # Calculate fitting total
    fitting_total = cart_data['total_price_with_fitting'] - cart_data['total_price']
    
    context = {
        'cart': cart_data.get('cart'),
        'cart_items': cart_data['cart_items'],
        'total_items': cart_data['total_items'],
        'total_price': cart_data['total_price'],
        'total_price_with_fitting': cart_data['total_price_with_fitting'],
        'fitting_total': fitting_total,
        'is_session_cart': cart_data['type'] == 'session',
        'breadcrumbs': [
            {'label': 'Shop', 'url': reverse('products:index')},
            {'label': 'Cart', 'url': None},
        ],
    }
    
    return render(request, 'cart/cart.html', context)


@require_POST
def add_to_cart(request, tyre_id):
    """Add a tyre to the cart (works for both anonymous and logged-in users)"""
    tyre = get_object_or_404(Tyre, id=tyre_id, is_active=True)
    
    quantity = int(request.POST.get('quantity', 1))
    include_fitting = request.POST.get('include_fitting', 'false') == 'true'
    fitting_zone_id = request.POST.get('fitting_zone_id')
    fitting_location_other = (request.POST.get('fitting_location_other') or '').strip()
    
    if quantity < 1:
        quantity = 1
    
    fitting_zone = None
    if fitting_zone_id and include_fitting:
        try:
            fitting_zone = ServiceZone.objects.get(id=fitting_zone_id, is_active=True)
        except ServiceZone.DoesNotExist:
            pass
    
    if request.user.is_authenticated:
        # Database cart for logged-in users
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Check if item already exists with same fitting option
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            tyre=tyre,
            include_fitting=include_fitting,
            defaults={
                'quantity': quantity,
                'fitting_zone': fitting_zone,
                'fitting_location_other': fitting_location_other if fitting_zone and fitting_zone.slug == 'other' else '',
            }
        )
        
        if not item_created:
            # Item exists, update quantity and zone info
            cart_item.quantity += quantity
            cart_item.fitting_zone = fitting_zone
            cart_item.fitting_location_other = fitting_location_other if (fitting_zone and fitting_zone.slug == 'other') else ''
            cart_item.save()
        
        cart_count = cart.get_total_items()
    else:
        # Session cart for anonymous users
        add_to_session_cart(request, tyre_id, quantity, include_fitting, fitting_zone_id=fitting_zone_id, fitting_location_other=fitting_location_other)
        session_data = get_session_cart_data(request)
        cart_count = session_data['total_items']
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        # AJAX request
        return JsonResponse({
            'success': True,
            'message': f'{tyre.name} added to cart',
            'cart_count': cart_count,
        })
    else:
        messages.success(request, f'{tyre.name} added to cart')
        return redirect('cart:view')


@require_POST
def remove_from_cart(request, item_id=None, item_key=None):
    """Remove an item from the cart (works for both anonymous and logged-in users)"""
    # Determine if this is a session cart request
    is_session_request = item_key is not None
    
    if request.user.is_authenticated and not is_session_request:
        # Database cart
        if not item_id:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        tyre_name = cart_item.tyre.name
        cart_item.delete()
        
        cart = Cart.objects.get(user=request.user)
        cart_count = cart.get_total_items()
        total_price = str(cart.get_total_price())
        total_price_with_fitting = str(cart.get_total_price_with_fitting())
    else:
        # Session cart
        if not item_key:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        
        session_data = get_session_cart_data(request)
        cart_items = session_data['cart_items']
        item_to_remove = next((item for item in cart_items if item['key'] == item_key), None)
        
        if not item_to_remove:
            return JsonResponse({'success': False, 'message': 'Item not found'}, status=404)
        
        tyre_name = item_to_remove['tyre'].name
        remove_from_session_cart(request, item_key)
        
        updated_data = get_session_cart_data(request)
        cart_count = updated_data['total_items']
        total_price = str(updated_data['total_price'])
        total_price_with_fitting = str(updated_data['total_price_with_fitting'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'message': f'{tyre_name} removed from cart',
            'cart_count': cart_count,
            'total_price': total_price,
            'total_price_with_fitting': total_price_with_fitting,
        })
    else:
        messages.success(request, f'{tyre_name} removed from cart')
        return redirect('cart:view')


@require_POST
def update_cart_item(request, item_id=None, item_key=None):
    """Update quantity of a cart item (works for both anonymous and logged-in users)"""
    quantity = int(request.POST.get('quantity', 1))
    if quantity < 1:
        quantity = 1
    
    # Determine if this is a session cart request
    is_session_request = item_key is not None
    
    if request.user.is_authenticated and not is_session_request:
        # Database cart
        if not item_id:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        cart_item.quantity = quantity
        cart_item.save()
        
        cart = cart_item.cart
        cart_count = cart.get_total_items()
        item_total = str(cart_item.get_total_price())
        item_total_with_fitting = str(cart_item.get_total_price_with_fitting())
        total_price = str(cart.get_total_price())
        total_price_with_fitting = str(cart.get_total_price_with_fitting())
    else:
        # Session cart
        if not item_key:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        
        update_session_cart_item(request, item_key, quantity)
        updated_data = get_session_cart_data(request)
        
        # Find the updated item
        updated_item = next((item for item in updated_data['cart_items'] if item['key'] == item_key), None)
        if not updated_item:
            return JsonResponse({'success': False, 'message': 'Item not found'}, status=404)
        
        cart_count = updated_data['total_items']
        item_total = str(updated_item['item_total'])
        item_total_with_fitting = str(updated_item['item_total_with_fitting'])
        total_price = str(updated_data['total_price'])
        total_price_with_fitting = str(updated_data['total_price_with_fitting'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'item_total': item_total,
            'item_total_with_fitting': item_total_with_fitting,
            'cart_count': cart_count,
            'total_price': total_price,
            'total_price_with_fitting': total_price_with_fitting,
        })
    else:
        return redirect('cart:view')


@require_POST
def toggle_fitting(request, item_id=None, item_key=None):
    """Toggle fitting option for a cart item (works for both anonymous and logged-in users)"""
    # Determine if this is a session cart request
    is_session_request = item_key is not None
    
    if request.user.is_authenticated and not is_session_request:
        # Database cart
        if not item_id:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        
        # Check if another item exists with opposite fitting option
        existing_item = CartItem.objects.filter(
            cart=cart_item.cart,
            tyre=cart_item.tyre,
            include_fitting=not cart_item.include_fitting
        ).first()
        
        if existing_item:
            # Merge quantities
            existing_item.quantity += cart_item.quantity
            existing_item.save()
            cart_item.delete()
            cart_item = existing_item
        else:
            # Toggle fitting
            cart_item.include_fitting = not cart_item.include_fitting
            cart_item.save()
        
        cart = cart_item.cart
        include_fitting = cart_item.include_fitting
        item_total = str(cart_item.get_total_price())
        item_total_with_fitting = str(cart_item.get_total_price_with_fitting())
        total_price = str(cart.get_total_price())
        total_price_with_fitting = str(cart.get_total_price_with_fitting())
    else:
        # Session cart - remove old item and add new one with toggled fitting
        if not item_key:
            return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)
        
        session_data = get_session_cart_data(request)
        item_to_toggle = next((item for item in session_data['cart_items'] if item['key'] == item_key), None)
        
        if not item_to_toggle:
            return JsonResponse({'success': False, 'message': 'Item not found'}, status=404)
        
        tyre_id = item_to_toggle['tyre'].id
        quantity = item_to_toggle['quantity']
        new_include_fitting = not item_to_toggle['include_fitting']
        
        # Remove old item
        remove_from_session_cart(request, item_key)
        
        # Add new item with toggled fitting
        add_to_session_cart(request, tyre_id, quantity, new_include_fitting)
        
        updated_data = get_session_cart_data(request)
        new_key = f"{tyre_id}_{'fitting' if new_include_fitting else 'no_fitting'}"
        updated_item = next((item for item in updated_data['cart_items'] if item['key'] == new_key), None)
        
        if not updated_item:
            return JsonResponse({'success': False, 'message': 'Error updating item'}, status=500)
        
        include_fitting = new_include_fitting
        item_total = str(updated_item['item_total'])
        item_total_with_fitting = str(updated_item['item_total_with_fitting'])
        total_price = str(updated_data['total_price'])
        total_price_with_fitting = str(updated_data['total_price_with_fitting'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'include_fitting': include_fitting,
            'item_total': item_total,
            'item_total_with_fitting': item_total_with_fitting,
            'total_price': total_price,
            'total_price_with_fitting': total_price_with_fitting,
        })
    else:
        return redirect('cart:view')


def get_cart_count(request):
    """Get cart item count for AJAX requests (works for both anonymous and logged-in users)"""
    cart_data = get_cart_for_user(request)
    return JsonResponse({
        'count': cart_data['total_items']
    })


def cart_sidebar(request):
    """Get cart sidebar content for AJAX requests (works for both anonymous and logged-in users)"""
    cart_data = get_cart_for_user(request)
    
    context = {
        'cart': cart_data.get('cart'),
        'cart_items': cart_data['cart_items'],
        'total_items': cart_data['total_items'],
        'total_price': cart_data['total_price'],
        'total_price_with_fitting': cart_data['total_price_with_fitting'],
        'is_session_cart': cart_data['type'] == 'session',
    }
    
    # For AJAX requests, return only the body content
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        from django.template.loader import render_to_string
        html = render_to_string('cart/cart_sidebar_body.html', context, request=request)
        return JsonResponse({'html': html})
    
    return render(request, 'cart/cart_sidebar.html', context)


@login_required
def checkout(request):
    """Checkout page - requires login and address/phone"""
    cart_data = get_cart_for_user(request)
    
    # Check if cart is empty
    if cart_data['total_items'] == 0:
        messages.warning(request, 'Your cart is empty. Add items to cart before checkout.')
        return redirect('cart:view')
    
    # Get or create user profile
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    # Get user email and name
    user_email = request.user.email
    user_name = request.user.get_full_name() or request.user.username
    
    # If user logged in via Google, get name from profile
    if profile.is_google_user and profile.google_name:
        user_name = profile.google_name
    elif not user_name or user_name == request.user.username:
        # Try to get from first_name and last_name
        if request.user.first_name or request.user.last_name:
            user_name = f"{request.user.first_name} {request.user.last_name}".strip()
    
    # Check if address and phone are already set
    has_complete_info = profile.phone_number and profile.address
    
    # Calculate fitting total
    fitting_total = cart_data['total_price_with_fitting'] - cart_data['total_price']
    
    # Check if cart has any fitting items
    has_fitting_items = any(
        item.include_fitting if hasattr(item, 'include_fitting') else item.get('include_fitting')
        for item in cart_data['cart_items']
    )
    
    # Get service zones and current fitting zone (when cart has fitting items)
    service_zones = []
    current_fitting_zone_id = None
    current_fitting_location_other = ''
    if has_fitting_items:
        service_zones = ServiceZone.objects.filter(is_active=True).order_by('order', 'name')
        # Pre-fill from first fitting item if already set
        for item in cart_data['cart_items']:
            if hasattr(item, 'include_fitting') and item.include_fitting:
                if item.fitting_zone:
                    current_fitting_zone_id = item.fitting_zone.id
                    current_fitting_location_other = item.fitting_location_other or ''
                break
            elif item.get('include_fitting'):
                if item.get('fitting_zone'):
                    current_fitting_zone_id = item['fitting_zone'].id
                    current_fitting_location_other = item.get('fitting_location_other', '')
                break
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST, instance=profile)
        if form.is_valid():
            # Update fitting location for fitting items if provided
            if has_fitting_items:
                fitting_zone_id = request.POST.get('fitting_zone_id')
                fitting_location_other = (request.POST.get('fitting_location_other') or '').strip()
                if not fitting_zone_id:
                    form.add_error(None, 'Please select a service zone for onsite fitting.')
                else:
                    # Validate "Other" zone requires custom location
                    try:
                        zone = ServiceZone.objects.get(id=fitting_zone_id, is_active=True)
                        if zone.slug == 'other' and not fitting_location_other:
                            form.add_error(None, 'Please enter your location for the "Other" service zone.')
                        else:
                            update_fitting_location_for_cart(request, fitting_zone_id, fitting_location_other)
                            # Re-fetch cart data after update (prices may have changed with zone)
                            cart_data = get_cart_for_user(request)
                            fitting_total = cart_data['total_price_with_fitting'] - cart_data['total_price']
                    except (ServiceZone.DoesNotExist, ValueError, TypeError):
                        form.add_error(None, 'Invalid service zone selected.')
                
                if form.errors:
                    context = {
                        'cart': cart_data.get('cart'),
                        'cart_items': cart_data['cart_items'],
                        'total_items': cart_data['total_items'],
                        'total_price': cart_data['total_price'],
                        'total_price_with_fitting': cart_data['total_price_with_fitting'],
                        'fitting_total': fitting_total,
                        'is_session_cart': cart_data['type'] == 'session',
                        'form': form,
                        'user_email': user_email,
                        'user_name': user_name,
                        'has_complete_info': has_complete_info,
                        'profile': profile,
                        'has_fitting_items': has_fitting_items,
                        'service_zones': service_zones,
                        'current_fitting_zone_id': current_fitting_zone_id,
                        'current_fitting_location_other': current_fitting_location_other,
                        'breadcrumbs': [
                            {'label': 'Shop', 'url': reverse('products:index')},
                            {'label': 'Cart', 'url': reverse('cart:view')},
                            {'label': 'Checkout', 'url': None},
                        ],
                    }
                    return render(request, 'cart/checkout.html', context)
            form.save()
            # Store payment method in session for confirmation page
            payment_method = form.cleaned_data.get('payment_method', 'online')
            request.session['checkout_payment_method'] = payment_method
            messages.success(request, 'Your information has been saved.')
            return redirect('cart:checkout_confirm')
    else:
        form = CheckoutForm(instance=profile)
    
    context = {
        'cart': cart_data.get('cart'),
        'cart_items': cart_data['cart_items'],
        'total_items': cart_data['total_items'],
        'total_price': cart_data['total_price'],
        'total_price_with_fitting': cart_data['total_price_with_fitting'],
        'fitting_total': fitting_total,
        'is_session_cart': cart_data['type'] == 'session',
        'form': form,
        'user_email': user_email,
        'user_name': user_name,
        'has_complete_info': has_complete_info,
        'profile': profile,
        'has_fitting_items': has_fitting_items,
        'service_zones': service_zones,
        'current_fitting_zone_id': current_fitting_zone_id,
        'current_fitting_location_other': current_fitting_location_other,
        'breadcrumbs': [
            {'label': 'Shop', 'url': reverse('products:index')},
            {'label': 'Cart', 'url': reverse('cart:view')},
            {'label': 'Checkout', 'url': None},
        ],
    }
    
    return render(request, 'cart/checkout.html', context)


@login_required
def checkout_confirm(request):
    """Checkout confirmation page"""
    cart_data = get_cart_for_user(request)
    
    # Check if cart is empty
    if cart_data['total_items'] == 0:
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart:view')
    
    # Get user profile and verify required info
    try:
        profile = UserProfile.objects.get(user=request.user)
        if not profile.phone_number or not profile.address:
            messages.error(request, 'Please complete your address and phone number before checkout.')
            return redirect('cart:checkout')
    except UserProfile.DoesNotExist:
        messages.error(request, 'Please complete your address and phone number before checkout.')
        return redirect('cart:checkout')
    
    # Get user email and name
    user_email = request.user.email
    user_name = request.user.get_full_name() or request.user.username
    
    # If user logged in via Google, get name from profile
    if profile.is_google_user and profile.google_name:
        user_name = profile.google_name
    elif not user_name or user_name == request.user.username:
        # Try to get from first_name and last_name
        if request.user.first_name or request.user.last_name:
            user_name = f"{request.user.first_name} {request.user.last_name}".strip()
    
    # Calculate fitting total
    fitting_total = cart_data['total_price_with_fitting'] - cart_data['total_price']
    
    # Get payment method from session
    payment_method = request.session.get('checkout_payment_method', 'cash_on_delivery')
    
    # Get service zones and current fitting zone (show when cart has items)
    has_fitting_items = any(
        item.include_fitting if hasattr(item, 'include_fitting') else item.get('include_fitting')
        for item in cart_data['cart_items']
    )
    service_zones = []
    current_fitting_zone_id = None
    current_fitting_location_other = ''
    # Always load service zones when cart has items (for adding or changing fitting)
    if cart_data['total_items'] > 0:
        service_zones = ServiceZone.objects.filter(is_active=True).order_by('order', 'name')
        for item in cart_data['cart_items']:
            include_fitting = item.include_fitting if hasattr(item, 'include_fitting') else item.get('include_fitting', False)
            if not include_fitting:
                continue
            if hasattr(item, 'fitting_zone'):
                if item.fitting_zone:
                    current_fitting_zone_id = item.fitting_zone.id
                    current_fitting_location_other = item.fitting_location_other or ''
                    break
            elif item.get('fitting_zone'):
                current_fitting_zone_id = item['fitting_zone'].id
                current_fitting_location_other = item.get('fitting_location_other', '')
                break
    
    context = {
        'cart': cart_data.get('cart'),
        'cart_items': cart_data['cart_items'],
        'total_items': cart_data['total_items'],
        'total_price': cart_data['total_price'],
        'total_price_with_fitting': cart_data['total_price_with_fitting'],
        'fitting_total': fitting_total,
        'is_session_cart': cart_data['type'] == 'session',
        'user_email': user_email,
        'user_name': user_name,
        'phone_number': profile.phone_number,
        'address': profile.address,
        'payment_method': payment_method,
        'has_fitting_items': has_fitting_items,
        'service_zones': service_zones,
        'current_fitting_zone_id': current_fitting_zone_id,
        'current_fitting_location_other': current_fitting_location_other,
        'show_fitting_section': len(service_zones) > 0,
    }
    
    return render(request, 'cart/checkout_confirm.html', context)
