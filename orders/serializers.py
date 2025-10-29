from rest_framework import serializers
from .models import Order
from menu.serializers import MenuItemSerializer
from menu.models import MenuItem

class OrderSerializer(serializers.ModelSerializer):
    items = MenuItemSerializer(many=True, read_only=True)
    item_ids = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.all(), many=True, write_only=True, source='items'
    )

    class Meta:
        model = Order
        fields = ['id', 'customer_name', 'items', 'item_ids', 'created_at']
