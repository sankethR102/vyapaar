from rest_framework import serializers
from .models import *

class SellerProductSerializer(
    serializers.ModelSerializer
):

    product = serializers.CharField(
        source='product.name'
    )

    seller = serializers.CharField(
        source='seller.username'
    )

    class Meta:

        model = SellerProduct

        fields = [

            'id',

            'product',

            'seller',

            'price',

            'stock'
        ]
class ProductSerializer(serializers.ModelSerializer):

    category = serializers.CharField(
        source='category.name'
    )

    sellers = SellerProductSerializer(
        source='sellerproduct_set',
        many=True
    )

    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product

        fields = [
            'id',
            'name',
            'description',
            'category',
            'unit',
            'image_url',
            'sellers'
        ]

    def get_image_url(self, obj):

        return f"/media/default_products/{obj.image}"

class OrderItemSerializer(serializers.ModelSerializer):

    product = serializers.CharField(
        source='seller_product.product.name'
    )

    seller = serializers.CharField(
        source='seller_product.seller.username'
    )

    image_url = serializers.SerializerMethodField()

    class Meta:

        model = OrderItem

        fields = [
            'product',
            'seller',
            'quantity',
            'price',
            'image_url'
        ]

    def get_image_url(self, obj):

        return (
            f"/media/default_products/"
            f"{obj.seller_product.product.image}"
        )


class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(
        source='orderitem_set',
        many=True
    )

    class Meta:

        model = Order

        fields = [
            'id',
            'total_price',
            'status',
            'created_at',
            'items'
        ]


class SellerOrderSerializer(serializers.ModelSerializer):

    product = serializers.CharField(
        source='seller_product.product.name'
    )

    buyer = serializers.CharField(
        source='order.user.username'
    )

    status = serializers.CharField(
        source='order.status'
    )

    order_id = serializers.IntegerField(
    source='order.id'
    )

    image_url = serializers.SerializerMethodField()

    class Meta:

        model = OrderItem

        fields = [
            'id',
            'product',
            'buyer',
            'quantity',
            'price',
            'status',
            'image_url',
            'order_id'
        ]

    def get_image_url(self, obj):

        return (
            f"/media/default_products/"
            f"{obj.seller_product.product.image}"
        )