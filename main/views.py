from urllib import request

from django.shortcuts import redirect, render
from django.shortcuts import redirect, get_object_or_404

from main.models import Category, Dish, Order, DishInOrder
def home(request):
    categories = Category.objects.all()
    context = {
        'categories': categories
    }

    return render(request, 'home.html', context)

def add_to_order(request, dish_id):
    # Логіка для додавання страви до замовлення
    if request.method == 'POST':
        # Тут можна реалізувати логіку додавання страви до замовлення
        dish = Dish.objects.get(id=dish_id)
        cart = request.session.get('cart', {})
        if str(dish_id) in cart:
            cart[str(dish_id)] += 1
        else:
            cart[str(dish_id)] = 1
        request.session['cart'] = cart
    return redirect('home')

def view_cart(request):
    cart = request.session.get('cart', {})
    dishes_in_cart = []
    total_price = 0

    for dish_id, quantity in cart.items():
        dish = Dish.objects.get(id=dish_id)
        dishes_in_cart.append({
            'dish': dish,
            'quantity': quantity,
            'total_price': dish.price * quantity
        })
        total_price += dish.price * quantity

    context = {
        'dishes_in_cart': dishes_in_cart,
        'total_price': total_price
    }
    return render(request, 'cart.html', context)

def remove_from_order(request, dish_id):
    # Логіка для видалення страви з замовлення
    if request.method == 'POST':
        # Тут можна реалізувати логіку додавання страви до замовлення
        dish = Dish.objects.get(id=dish_id)
        cart = request.session.get('cart', {})
        if str(dish_id) in cart:
            cart[str(dish_id)] += -1
            if cart[str(dish_id)] <= 0:
                del cart[str(dish_id)]
        request.session['cart'] = cart
    return redirect('view_cart')

def checkout(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        adress = request.POST.get('adress')
        payment_method = request.POST.get('payment_method')
        comments = request.POST.get('comments')
        cart = request.session.get('cart', {})
        total_price = 0
        for dish_id, quantity in cart.items():
            dish = Dish.objects.get(id=dish_id)
            total_price += dish.price * quantity
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            name=name,
            phone=phone,
            adress=adress,
            payment_method=payment_method,
            comments=comments,
            total_price=total_price
        )
        for dish_id, quantity in cart.items():
            dish = Dish.objects.get(id=dish_id)
            DishInOrder.objects.create(
                order=order,
                dish=dish,
                quantity=quantity
            )
        # Очищення кошика після оформлення замовлення
        del request.session['cart']
        return redirect('home')
    return render(request, 'checkout.html')



# Create your views here.
