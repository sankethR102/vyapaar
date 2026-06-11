from django.urls import path
from .views import *
urlpatterns=[
    #buyer
    path('products/',product_list),
    path('products/<int:id>/',product_details),
    path('products/search/', search_products),

    #buyer cart

    path('cart/add/', add_to_cart),
    path('cart/remove/<int:id>/', remove_from_cart),
    path('cart/', view_cart),
    path('cart/update/<int:id>/', update_quantity),

    #seller 

    path('seller/products/add/', add_seller_product),
    path('seller/products/', seller_products),
    path('seller/products/update/<int:id>/', update_seller_product),
    path('seller/products/delete/<int:id>/', delete_seller_product),
    

    #placeorders buyer's side
    path('orders/place/', place_order),
    path('orders/', my_orders),

    #seller side
    path('seller/orders/', seller_orders),
    path('seller/orders/update/<int:id>/',update_order_status),
]