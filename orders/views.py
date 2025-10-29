from django.shortcuts import render, redirect
from .models import Order
from menu.models import Menu
from django import forms
from django.db.models import Sum, F, FloatField
from django.db.models.functions import TruncDate
import json

class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['item', 'quantity']
        widgets = {
            'item': forms.Select(attrs={'class': 'form-select'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-input', 'min': 1}),
        }

def order_list(request):
    orders = Order.objects.all().order_by('-ordered_at')

    # --- Filtering ---
    item_name = request.GET.get('item')
    date = request.GET.get('date')

    if item_name:
        orders = orders.filter(item__name__icontains=item_name)
    if date:
        orders = orders.filter(ordered_at__date=date)

    # --- Add total price for each order ---
    for order in orders:
        if order.item:
            order.total_price = order.item.price * order.quantity
        else:
            order.total_price = 0

    # --- Total revenue ---
    total_revenue = orders.aggregate(
        revenue=Sum(F('quantity') * F('item__price'), output_field=FloatField())
    )['revenue'] or 0

    total_orders = orders.count()
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0

    # --- Chart: Revenue by Date ---
    revenue_by_date = (
        orders.annotate(date=TruncDate('ordered_at'))
        .values('date')
        .annotate(total=Sum(F('quantity') * F('item__price'), output_field=FloatField()))
        .order_by('date')
    )

    dates = [entry['date'].strftime('%Y-%m-%d') for entry in revenue_by_date]
    totals = [entry['total'] for entry in revenue_by_date]

    # --- Chart: Top Selling Items ---
    top_items = (
        orders.values('item__name')
        .annotate(total_quantity=Sum('quantity'))
        .order_by('-total_quantity')[:5]
    )

    top_item_names = [item['item__name'] for item in top_items]
    top_item_quantities = [item['total_quantity'] for item in top_items]

    context = {
        'orders': orders,
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'avg_order_value': round(avg_order_value, 2),
        'dates': json.dumps(dates),
        'totals': json.dumps(totals),
        'top_item_names': json.dumps(top_item_names),
        'top_item_quantities': json.dumps(top_item_quantities),
    }

    return render(request, 'orders/order_list.html', context)

def create_order(request):
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('order_list')
    else:
        form = OrderForm()
    return render(request, 'orders/create_order.html', {'form': form})
