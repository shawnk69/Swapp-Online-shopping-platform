from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add_new_item', views.add_new_item, name='add_new_item'),
    path('profile', views.profile, name='profile'),
    path('update_product/<int:product_id>', views.update_product, name='update_product'),
    path('delete_product/<int:product_id>', views.delete_product, name='delete_product'),
    path('delete_user/<int:user_id>', views.delete_user, name='delete_user'),
    path('update_user', views.update_user, name='update_user'),
    path('view_product/<int:product_id>', views.view_product, name='view_product'),
    path('change_password', views.change_password, name='change_password'),
    path('chat_head', views.chat_head, name='chat_head'),
    path('send_message/<int:product_id>', views.send_message, name='send_message'),
    path('chat/<int:product_id>/<int:user_id>', views.chat, name='chat'),
    path('send_message_new/<int:product_id>', views.send_message_new, name='send_message_new'),
    path('search_products', views.search_products, name='search_products'),
    path('view_by_category/<str:category>', views.view_by_category, name='view_by_category')
]
