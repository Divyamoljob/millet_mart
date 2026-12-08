from .models import Cart

def cart_summary(request):
    """
    Context processor to make cart items count and total price available in all templates.
    """
    if request.user.is_authenticated and not request.user.is_staff:
        try:
            cart, _ = Cart.objects.get_or_create(user=request.user)
            return {
                'cart_item_count': cart.total_items,
                'cart_total_price': cart.total_price
            }
        except Exception:
            return {'cart_item_count': 0, 'cart_total_price': 0}
    return {'cart_item_count': 0, 'cart_total_price': 0}
