from django.shortcuts import render,redirect
from django.http import HttpResponse
from .models.product import Product
from .models.category import Category
from .models.customer import Customer
from .models.cart import Cart
from .models.order import OrderDetail
from django.contrib import messages
from django.views import View
from django.db.models import Q
from django.http import JsonResponse
from django.utils import timezone


def home(request):
    products=Product.get_all_products()
    category=Category.get_all_categories()
    category_id=request.GET.get('category')
    if category_id:
        products=Product.objects.filter(category_id=category_id)
    data={
        'product':products,
        'category':category
    }
    if request.session.has_key('phone'):
        phone=request.session['phone']
        totalItems=Cart.objects.filter(phone=phone).count()
        customer=Customer.objects.filter(phone=phone)
        for c in customer:
            name=c.name
        data['name']=name
        data['totalItems']=totalItems
    return render(request,'home.html',data)






def signup(request):
    mobile = request.POST.get('mobile')
    if request.method == 'POST':
        name = request.POST.get('name')
        mobile = request.POST.get('mobile')
        mobile = request.POST.get('mobile')

        if len(mobile) != 10 or not mobile.isdigit():
            return render(request, 'signup.html', {
                'error': 'Enter a valid 10 digit mobile number'
            })

        if Customer.objects.filter(phone=mobile).exists():
            return render(request, 'signup.html', {
                'error': 'Mobile number already exists!'
            })
        customer = Customer(name=name,phone=mobile)

        customer.save()
        message = "Account created successfully!"
        return render(request, 'signup.html', { 'message': message})
    return render(request, 'signup.html')



def login(request):
    if request.method == 'POST':
        phone = request.POST.get('phone')
        customer = Customer.objects.filter(phone=phone).first()
        if customer:
            request.session['phone']=phone
            return redirect('/')
        else:
            return render(request, 'login.html', {
                'error': 'Mobile number is invalid'
            })

    return render(request, 'login.html')



def productdetails(request, pk):
    product = Product.objects.get(pk=pk)
    item_already_in_cart = False
    if request.session.has_key('phone'):
        phone = request.session['phone']
        totalItems=len(Cart.objects.filter(phone=phone))
        item_already_in_cart = Cart.objects.filter( Q(product=product.id) & Q(phone=phone)).exists()
        customer=Customer.objects.filter(phone=phone)
        for c in customer:
            name=c.name
        data = {
            'i': product,
            'item_already_in_cart': item_already_in_cart,
            'name':name,
            'totalItems':totalItems
        }

    return render(request, 'productdetails.html', data)





def logout(request):
    if request.session.has_key('phone'):
        del request.session['phone']
        return redirect('login')
    else:
        return redirect('login')


def add_to_cart(request):
    phone=request.session['phone']
    product_id=request.GET.get('prod_id')
    product_name=Product.objects.get(id=product_id)
    product=Product.objects.filter(id=product_id)
    for p in product:
        image=p.image
        price=p.price
        Cart(phone=phone,product=product_name,image=image,price=price).save()
        return redirect('home')



def showcart(request):
    totalItems=0
    if request.session.has_key('phone'):
            phone = request.session['phone']
            totalItems=len(Cart.objects.filter(phone=phone))
            
            customer=Customer.objects.filter(phone=phone)
            for c in customer:
                name=c.name
                cart=Cart.objects.filter(phone=phone)
                data={
                    'name':name,
                    'totalItems':totalItems,
                    'cart':cart
                }
                if cart:
                    return render(request,'showcart.html',data)
                else:
                    return render(request,'emptycart.html',data)



def plus_cart(request):
    if request.session.has_key('phone'):
        phone=request.session['phone']
        product_id=request.GET.get('prod_id')
        cart = Cart.objects.get(
            Q(product=product_id) & Q(phone=phone)
        )
        cart.quantity+=1
        cart.save()
        return JsonResponse({'quantity': cart.quantity})
    return JsonResponse({'error': 'Please login'})


def minus_cart(request):
    if request.session.has_key('phone'):
        phone = request.session['phone']
        product_id = request.GET.get('prod_id')
        cart = Cart.objects.get(
            Q(product=product_id) & Q(phone=phone)
        )
        cart.quantity-=1
        cart.save()
        return JsonResponse({'quantity': cart.quantity})
    return JsonResponse({'error': 'Please login'})

def remove_cart(request):
    if request.session.has_key('phone'):
        phone = request.session['phone']
        product_id = request.GET.get('prod_id')
        Cart.objects.filter(
            Q(product=product_id) & Q(phone=phone)
        ).delete()

        return JsonResponse({'message': 'Product removed'})


def checkout(request):
    totalItems = 0
    if request.session.has_key('phone'):
        phone = request.session['phone']
        cart_product = Cart.objects.filter(phone=phone)
        for c in cart_product:
            order = OrderDetail.objects.filter(
                user=phone,
                product_name=c.product.name,
                ordered_date__date=timezone.now().date()
            ).first()
            if order:
                order.qty += c.quantity
                order.save()
            else:
                OrderDetail(
                    user=phone,
                    product_name=c.product.name,
                    image=c.image,
                    qty=c.quantity,
                    price=c.price
                ).save()

        cart_product.delete()
        totalItems = Cart.objects.filter(phone=phone).count()
        customer = Customer.objects.filter(phone=phone)
        for c in customer:
            name = c.name

        data = {
            'name': name,
            'totalItems': totalItems
        }

        return render(request, 'emptycart.html', data)
    else:
        return redirect('login')


def order(request):
    totalItems = 0
    if request.session.has_key('phone'):
        phone = request.session['phone']

        order = OrderDetail.objects.filter(user=phone)
        totalItems = Cart.objects.filter(phone=phone).count()

        customer = Customer.objects.filter(phone=phone)

        name = ''
        for c in customer:
            name = c.name

        data = {
            'order': order,
            'name': name,
            'totalitems': totalItems
        }

        if order.exists():
            return render(request, 'order.html', data)
        else:
            return render(request, 'noorders.html', data)

    else:
        return redirect('login')


def search(request):
    totalItems = 0
    if request.session.has_key('phone'):
        phone = request.session['phone']
        query=request.GET.get('query')
        search=Product.objects.filter(name__contains=query)
        category=Category.get_all_categories()
        order = OrderDetail.objects.filter(user=phone)
        totalItems = Cart.objects.filter(phone=phone).count()
        customer = Customer.objects.filter(phone=phone)
        name = ''
        for c in customer:
            name = c.name
        data={
            'name':name,
            'totalitems':totalItems,
            'search':search,
            'category':category,
            'query':query
        }
        return render(request,'search.html',data)
    else:
        return redirect('login')

       


       
   
