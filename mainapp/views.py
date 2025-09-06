from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from products.models import *
from django.contrib.auth.models import User, auth
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.db.models import Q




# Create your views here.
def home(request):
    product_set = Product.objects.all().order_by('-pk')
    context = {
        'product_set': product_set,
        'unique_categories' : Product.objects.values('category').distinct()
    }
    return render(request, 'mainapp/home.html', context)


@login_required(login_url='login')
def add_new_item(request):
    user = request.user
    if user.is_superuser:
        if request.method == 'POST':
            p = Product()
            p.name = request.POST.get('name')
            p.category = request.POST.get('category').upper()
            p.description = request.POST.get('description')
            p.price = float(request.POST.get('price'))
            p.image = request.FILES.get('image')
            p.added_by = user
            p.save()
            messages.success(request, 'Successfully Listed The Product')
            return redirect('add_new_item')
        else:
            return render(request, 'mainapp/add_new_item.html', {'unique_categories' : Product.objects.values('category').distinct()})
    else:
        # will redirect to login
        return redirect('login')

@login_required(login_url='login')
def profile(request):
    user = request.user
    if user.is_superuser:
        context = {
            'product_set': Product.objects.all().order_by('-pk'),
            'user_set': User.objects.filter(is_superuser=False),
            'unique_categories' : Product.objects.values('category').distinct()
        }
        return render(request, 'mainapp/admin_profile.html', context)
    else:
        return render(request, 'mainapp/customer_profile.html', {'unique_categories' : Product.objects.values('category').distinct()})


@login_required(login_url='login')
def update_product(request, product_id):
    user = request.user
    if user.is_superuser:
        p = Product.objects.get(pk=product_id)
        p.name = request.POST.get('name')
        p.category = request.POST.get('category').upper()
        p.description = request.POST.get('description')
        p.price = float(request.POST.get('price'))

        if request.FILES.get('image'):
            p.image = request.FILES.get('image')
        
        p.save()

        return redirect(request.META.get('HTTP_REFERER'))


@login_required(login_url='login')
def delete_product(request, product_id):
    user = request.user
    if user.is_superuser:
        p = Product.objects.get(pk=product_id)
        p.delete()

        return redirect('profile')


@login_required(login_url='login')
def delete_user(request, user_id):
    user = request.user
    if user.is_superuser:
        p = User.objects.get(pk=user_id)
        p.delete()

        return redirect('profile')


@login_required(login_url='login')
def update_user(request):
    user = request.user
    user.username = request.POST.get('username')
    user.email = request.POST.get('email')
    user.first_name = request.POST.get('first_name')
    user.last_name = request.POST.get('last_name')
    user.save()

    return redirect('profile')

@login_required(login_url='login')
def change_password(request):
    user = request.user
    user.set_password(request.POST.get('password'))
    user.save()
    auth.login(request, user)
         
    return redirect('profile')

def view_product(request, product_id):
    p = Product.objects.get(pk=product_id)

    related_products = Product.objects.all()[:3]

    context = {
        'product': p,
        'related_products': related_products,
        'unique_categories' : Product.objects.values('category').distinct()
    }

    return render(request, 'mainapp/view_product.html', context)


@login_required(login_url='login')
def chat_head(request):
    if request.user.is_superuser:
        chat_heads = ChatHead.objects.all().order_by('-pk')
    else:
        chat_heads = ChatHead.objects.filter(user=request.user).order_by('-pk')
    context = {
        'chat_heads': chat_heads,
        'unique_categories' : Product.objects.values('category').distinct()
    }
    return render(request, 'mainapp/chat_head.html', context)


@login_required(login_url='login')
def send_message(request, product_id):
    if request.method == 'POST':
        message = request.POST.get('message')
        user = request.user

        product = Product.objects.get(pk=product_id)
        chat_heads = ChatHead.objects.filter(product=product, user=user)

        if chat_heads.count() == 0:
            chat_heads = ChatHead()
            chat_heads.product = product
            chat_heads.user = user
            chat_heads.save()
        
        chat = Chat()
        chat.product=product
        chat.user=user
        chat.message=message
        chat.save()
    
    return redirect('chat_head')


@login_required(login_url='login')
def chat(request, product_id, user_id):
    user = User.objects.get(pk=user_id)
    product = Product.objects.get(pk=product_id)
   
    context = {
        'chats': Chat.objects.filter(Q(user=user) | Q(user__is_superuser=True), product=product),
        'product': product,
        'unique_categories' : Product.objects.values('category').distinct()
    }
    return render(request, 'mainapp/chat.html', context)


@login_required(login_url='login')
def send_message_new(request, product_id):
    if request.method == 'POST':
        message = request.POST.get('message')
        user = request.user

        if message and user.is_authenticated:
            product = get_object_or_404(Product, pk=product_id)
            if user.is_superuser:
                adm = User.objects.get(username='admin')
                chat = Chat.objects.create(product=product, user=adm, message=message)
            else:
                chat = Chat.objects.create(product=product, user=user, message=message)

            return JsonResponse({
                'status': 'success',
                'user_display': 'Seller' if user.is_superuser else f'{user.first_name} {user.last_name}',
                'timestamp': chat.timestamp.strftime('%Y-%m-%d %H:%M:%S')
            })

        return JsonResponse({'status': 'fail'})


def search_products(request):
    query = request.POST.get('search_text')
    print(query)

    if query:
        # Use Q objects to create a complex OR query
        results = Product.objects.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query) |
            Q(description__icontains=query)
        )
    else:
        results = Product.objects.all()

    return render(request, 'mainapp/search_results.html', {'product_set': results, 'query': query, 'unique_categories' : Product.objects.values('category').distinct()})


def view_by_category(request, category):
    context = {
        'product_set': Product.objects.filter(category=category),
        'unique_categories' : Product.objects.values('category').distinct(),
        'query': category, 
    }

    return render(request, 'mainapp/view_by_category.html', context)