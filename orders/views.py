from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from .models import Order, OrderItem
from cart.utils import get_cart_for_user, update_fitting_location_for_cart
from products.models import ServiceZone
from cart.models import Cart, CartItem
from users.models import UserProfile


@login_required
def place_order(request):
    """Place order from cart"""
    if request.method != 'POST':
        return redirect('cart:checkout_confirm')
    
    cart_data = get_cart_for_user(request)
    
    # Check if cart is empty
    if cart_data['total_items'] == 0:
        messages.error(request, 'Your cart is empty. Cannot place order.')
        return redirect('cart:view')
    
    # Get user profile
    try:
        profile = UserProfile.objects.get(user=request.user)
        if not profile.phone_number or not profile.address:
            messages.error(request, 'Please complete your address and phone number before placing order.')
            return redirect('cart:checkout')
    except UserProfile.DoesNotExist:
        messages.error(request, 'Please complete your address and phone number before placing order.')
        return redirect('cart:checkout')
    
    # Get payment method
    payment_method = request.POST.get('payment_method', 'online')
    
    # Update fitting location if provided (from confirmation page)
    fitting_zone_id = request.POST.get('fitting_zone_id')
    fitting_location_other = (request.POST.get('fitting_location_other') or '').strip()
    if fitting_zone_id:
        try:
            zone = ServiceZone.objects.get(id=fitting_zone_id, is_active=True)
            if zone.slug == 'other' and not fitting_location_other:
                messages.error(request, 'Please enter your location for the "Other" service zone.')
                return redirect('cart:checkout_confirm')
        except (ServiceZone.DoesNotExist, ValueError, TypeError):
            pass
        cart_data_before = get_cart_for_user(request)
        has_fitting = any(
            item.include_fitting if hasattr(item, 'include_fitting') else item.get('include_fitting')
            for item in cart_data_before['cart_items']
        )
        update_fitting_location_for_cart(
            request, fitting_zone_id, fitting_location_other,
            add_fitting_to_all=not has_fitting
        )
    
    # Re-fetch cart after potential fitting update
    cart_data = get_cart_for_user(request)
    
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
    
    # Calculate totals
    subtotal = cart_data['total_price']
    fitting_total = cart_data['total_price_with_fitting'] - cart_data['total_price']
    total_amount = cart_data['total_price_with_fitting']
    
    # Create order
    order = Order.objects.create(
        user=request.user,
        customer_name=user_name,
        customer_email=user_email,
        customer_phone=profile.phone_number,
        delivery_address=profile.address,
        payment_method=payment_method,
        subtotal=subtotal,
        fitting_total=fitting_total,
        total_amount=total_amount,
        status='pending'
    )
    
    # Fitting is fixed per order - assign to first fitting item
    fitting_total_amount = cart_data['total_price_with_fitting'] - cart_data['total_price']
    fitting_assigned = False

    # Create order items
    for item in cart_data['cart_items']:
        if cart_data['type'] == 'session':
            tyre = item['tyre']
            quantity = item['quantity']
            include_fitting = item['include_fitting']
            unit_price = item['item_total'] / quantity
            item_total = item['item_total']
            fitting_zone = item.get('fitting_zone')
            fitting_location_other = item.get('fitting_location_other', '')
        else:
            tyre = item.tyre
            quantity = item.quantity
            include_fitting = item.include_fitting
            unit_price = item.get_unit_price()
            item_total = item.get_total_price()
            fitting_zone = item.fitting_zone
            fitting_location_other = item.fitting_location_other or ''
        
        fitting_zone_name = fitting_zone.name if fitting_zone else ''
        # Assign full fitting to first fitting item
        fitting_price = fitting_total_amount if (include_fitting and not fitting_assigned) else Decimal('0.00')
        if include_fitting and not fitting_assigned:
            fitting_assigned = True
        
        OrderItem.objects.create(
            order=order,
            tyre=tyre,
            tyre_name=tyre.name,
            quantity=quantity,
            include_fitting=include_fitting,
            fitting_zone_name=fitting_zone_name,
            fitting_location_other=fitting_location_other,
            unit_price=unit_price,
            fitting_price=fitting_price,
            item_total=item_total
        )
    
    # Clear cart after order placement
    if cart_data['type'] == 'database':
        # Clear database cart
        cart = cart_data.get('cart')
        if cart:
            cart.items.all().delete()
    else:
        # Clear session cart
        if 'cart' in request.session:
            del request.session['cart']
            request.session.modified = True
    
    # Send confirmation email
    try:
        send_order_confirmation_email(order)
        messages.success(request, f'Order placed successfully! Order number: {order.order_number}. Confirmation email sent.')
    except Exception as e:
        # Order is still created even if email fails
        messages.success(request, f'Order placed successfully! Order number: {order.order_number}.')
        messages.warning(request, 'Could not send confirmation email. Please contact support.')
    
    # Redirect to order confirmation page
    return redirect('orders:order_confirmation', order_number=order.order_number)


def send_order_confirmation_email(order):
    """Send order confirmation email to customer"""
    subject = f'Order Confirmation - Order #{order.order_number}'
    
    # Render email template
    html_message = render_to_string('orders/email/order_confirmation.html', {
        'order': order,
    })
    
    # Plain text version
    text_message = f"""
Thank you for your order!

Order Number: {order.order_number}
Order Date: {order.created_at.strftime('%B %d, %Y at %I:%M %p')}

Customer Information:
Name: {order.customer_name}
Email: {order.customer_email}
Phone: {order.customer_phone}
Address: {order.delivery_address}

Order Items:
"""
    for item in order.items.all():
        text_message += f"- {item.quantity}x {item.tyre_name}"
        if item.include_fitting:
            text_message += " (with fitting)"
        text_message += f" - Rs {item.item_total + item.fitting_price}\n"
    
    text_message += f"""
Order Summary:
Subtotal: Rs {order.subtotal}
Fitting: Rs {order.fitting_total}
Total: Rs {order.total_amount}

Payment Method: {order.get_payment_method_display()}
Order Status: {order.get_status_display()}

We will process your order and update you on the status.

Thank you for shopping with us!
"""
    
    send_mail(
        subject=subject,
        message=text_message,
        from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@bototirepakistan.com',
        recipient_list=[order.customer_email],
        html_message=html_message,
        fail_silently=False,
    )


@login_required
def order_confirmation(request, order_number):
    """Order confirmation page after placing order"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    context = {
        'order': order,
    }
    
    return render(request, 'orders/order_confirmation.html', context)


@login_required
def order_detail(request, order_number):
    """View order details"""
    order = get_object_or_404(Order, order_number=order_number, user=request.user)
    
    # Get fitting location from first fitting item
    fitting_location = None
    for item in order.items.filter(include_fitting=True):
        if item.fitting_zone_name:
            fitting_location = item.fitting_zone_name
            if item.fitting_location_other:
                fitting_location += f' – {item.fitting_location_other}'
            break
    
    context = {
        'order': order,
        'fitting_location': fitting_location,
    }
    
    return render(request, 'orders/order_detail.html', context)


@login_required
def order_list(request):
    """List all orders for the logged-in user"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'orders': orders,
    }
    
    return render(request, 'orders/order_list.html', context)
