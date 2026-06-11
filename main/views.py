from rest_framework.response import Response
from rest_framework.decorators import api_view
import rest_framework.status as stat
from .serializer import *
from .models import *
from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import permission_classes


# Create your views here.
@api_view(['GET'])
def product_list(request):
    products=Product.objects.all()
    serializer=ProductSerializer(products,many=True)
    return Response(serializer.data,status=stat.HTTP_200_OK)

@api_view(['GET'])
def product_details(request,id):
    try:
        product=Product.objects.get(id=id)
    except Product.DoesNotExist:
        return Response({'message': 'Product not found'}, status=stat.HTTP_404_NOT_FOUND)
    serializer=ProductSerializer(product)
    return Response(serializer.data,status=stat.HTTP_200_OK)

@api_view(['GET'])
def search_products(request):

    query = request.GET.get('q')

    if query:

        products = Product.objects.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )

        serializer = ProductSerializer(products, many=True)

        return Response(
            serializer.data,
            status=stat.HTTP_200_OK
        )

    return Response(
        {'message': 'No search query provided'},
        status=stat.HTTP_400_BAD_REQUEST
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_to_cart(request):

    user = request.user

    if user.role != 'customer':
        return Response(
            {'message': 'Only buyers allowed'},status=403)

    data = request.data

    cart, created = Cart.objects.get_or_create(
        user=user
    )

    try:
        seller_product = SellerProduct.objects.get(
            id=data.get('seller_product_id')
        )

    except SellerProduct.DoesNotExist:

        return Response(
            {'message': 'Product not found'},
            status=404
        )

    quantity = int(data.get('quantity', 1))

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        seller_product=seller_product
    )

    if not created:

        cart_item.quantity += quantity

    else:

        cart_item.quantity = quantity

    cart_item.save()

    return Response(
        {'message': 'Added to cart'},
        status=200
    )
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_from_cart(request, id):

    user = request.user

    if user.role != 'customer':
        return Response({'message': 'Only buyers allowed'},status=403)

    # 🛒 user cart
    cart = Cart.objects.filter(user=user).first()

    if not cart:
        return Response(
            {'message': 'Cart not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    # 📦 cart item
    item = CartItem.objects.filter(
        cart=cart,
        id=id
    ).first()

    if item:
        item.delete()

        return Response(
            {'message': 'Item removed'},
            status=stat.HTTP_200_OK
        )

    return Response(
        {'message': 'Item not found'},
        status=stat.HTTP_404_NOT_FOUND
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def view_cart(request):

    user = request.user
    if user.role != 'customer':
        return Response({'message': 'Only buyers allowed'},status=403)

    cart = Cart.objects.filter(user=user).first()

    if not cart:
        return Response(
            {'message': 'Cart is empty'},
            status=stat.HTTP_404_NOT_FOUND
        )

    items = CartItem.objects.filter(cart=cart)

    data = []

    total_price = 0

    for item in items:

        item_total = item.seller_product.price * item.quantity

        total_price += item_total

        data.append({

            'cart_item_id': item.id,

            'product': item.seller_product.product.name,

            'image_url':
            f"/media/default_products/{item.seller_product.product.image}",

            'seller': item.seller_product.seller.username,

            'price': item.seller_product.price,

            'quantity': item.quantity,

            'total': item_total
        })

    return Response({

        'items': data,

        'grand_total': total_price

    })
@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_quantity(request, id):

    user = request.user
    if user.role != 'customer':
        return Response(
        {'message': 'Only buyers allowed'},
        status=403
    )

    cart = Cart.objects.filter(user=user).first()

    if not cart:
        return Response(
            {'message': 'Cart not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    item = CartItem.objects.filter(
        cart=cart,
        id=id
    ).first()

    if not item:
        return Response(
            {'message': 'Item not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    quantity = request.data.get('quantity')

    if not quantity or int(quantity) <= 0:
        return Response(
            {'message': 'Invalid quantity'},
            status=stat.HTTP_400_BAD_REQUEST
        )

    item.quantity = quantity
    item.save()

    return Response(
        {'message': 'Quantity updated'},
        status=stat.HTTP_200_OK
    )
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_seller_product(request):

    user = request.user

    if user.role != 'seller':
        return Response(
            {'message': 'Only sellers allowed'},
            status=stat.HTTP_403_FORBIDDEN
        )

    data = request.data

    try:
        product = Product.objects.get(
        name__iexact=data.get('product_name')
    )

    except Product.DoesNotExist:
        return Response(
            {'message': 'Product not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    seller_product = SellerProduct.objects.create(
        product=product,
        seller=user,
        price=data.get('price'),
        stock=data.get('stock')
    )

    serializer = SellerProductSerializer(
        seller_product
    )

    return Response(
        serializer.data,
        status=stat.HTTP_201_CREATED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seller_products(request):

    user = request.user

    if user.role != 'seller':
        return Response(
            {'message': 'Only sellers allowed'},
            status=stat.HTTP_403_FORBIDDEN
        )

    products = SellerProduct.objects.filter(
        seller=user
    )

    serializer = SellerProductSerializer(
        products,
        many=True
    )

    return Response(
        serializer.data,
        status=stat.HTTP_200_OK
    )

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_seller_product(request, id):

    user = request.user

    if user.role != 'seller':
        return Response(
            {'message': 'Only sellers allowed'},
            status=stat.HTTP_403_FORBIDDEN
        )

    item = SellerProduct.objects.filter(
        id=id,
        seller=user
    ).first()

    if not item:
        return Response(
            {'message': 'Product not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    data = request.data

    item.price = data.get('price', item.price)

    item.stock = data.get('stock', item.stock)

    item.save()

    serializer = SellerProductSerializer(item)

    return Response(
        serializer.data,
        status=stat.HTTP_200_OK
    )
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_seller_product(request, id):

    user = request.user

    if user.role != 'seller':
        return Response(
            {'message': 'Only sellers allowed'},
            status=stat.HTTP_403_FORBIDDEN
        )

    item = SellerProduct.objects.filter(
        id=id,
        seller=user
    ).first()

    if not item:
        return Response(
            {'message': 'Product not found'},
            status=stat.HTTP_404_NOT_FOUND
        )

    item.delete()

    return Response(
        {'message': 'Product deleted successfully'},
        status=stat.HTTP_200_OK
    )

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def place_order(request):

    user = request.user

    cart = Cart.objects.filter(user=user).first()

    if not cart:
        return Response(
            {'message': 'Cart not found'},
            status=404
        )

    items = CartItem.objects.filter(cart=cart)

    if not items.exists():
        return Response(
            {'message': 'Cart is empty'},
            status=400
        )

    total_price = 0

    for item in items:

        total_price += (
            item.seller_product.price *
            item.quantity
        )

    order = Order.objects.create(
        user=user,
        total_price=total_price
    )

    for item in items:

        OrderItem.objects.create(
            order=order,
            seller_product=item.seller_product,
            quantity=item.quantity,
            price=item.seller_product.price
        )

    items.delete()

    return Response(
        {'message': 'Order placed successfully'},
        status=201
    )

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_orders(request):

    user = request.user

    orders = Order.objects.filter(user=user)

    serializer = OrderSerializer(
        orders,
        many=True
    )

    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def seller_orders(request):

    user = request.user

    if user.role != 'seller':
        return Response(
            {'message': 'Only sellers allowed'},
            status=403
        )

    items = OrderItem.objects.filter(
        seller_product__seller=user
    )

    serializer = SellerOrderSerializer(
        items,
        many=True
    )

    return Response(serializer.data)

@api_view(['PUT'])
@permission_classes([IsAuthenticated])
def update_order_status(request, id):

    user = request.user

    if user.role != 'seller':

        return Response(
            {'message': 'Only sellers allowed'},
            status=403
        )

    order = Order.objects.filter(
        id=id
    ).first()

    if not order:

        return Response(
            {'message': 'Order not found'},
            status=404
        )

    # 🔒 check seller owns at least one item
    seller_has_item = OrderItem.objects.filter(
        order=order,
        seller_product__seller=user
    ).exists()

    if not seller_has_item:

        return Response(
            {'message': 'Not your order'},
            status=403
        )

    status_value = request.data.get('status')

    valid_statuses = [

    'pending',

    'accepted',

    'out_for_delivery'
]

    if status_value not in valid_statuses:

        return Response(
            {'message': 'Invalid status'},
            status=400
        )

    order.status = status_value

    order.save()

    return Response(
        {'message': 'Order status updated'},
        status=200
    )