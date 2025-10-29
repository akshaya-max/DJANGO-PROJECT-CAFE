from django.shortcuts import render
from .models import Menu
import qrcode
from io import BytesIO
import base64

def menu_list(request):
    # Fetch all menu items
    menu_items = Menu.objects.all()

    # First, try to get items marked manually as bestseller
    bestsellers = list(Menu.objects.filter(is_bestseller=True))

    # If no manual bestsellers, automatically select top 3
    if not bestsellers:
        bestsellers = list(menu_items[:3])

    # Temporarily mark them for template
    for item in menu_items:
        item.is_bestseller = item in bestsellers

    # Group by category, excluding bestsellers to avoid repetition
    categories = {}
    for category, _ in Menu._meta.get_field('category').choices:
        categories[category] = [item for item in menu_items if item.category == category and not item.is_bestseller]

    # Generate QR code
    menu_url = request.build_absolute_uri()
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=8,
        border=4,
    )
    qr.add_data(menu_url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    qr_image_base64 = base64.b64encode(buffer.getvalue()).decode()

    return render(request, 'menu/menu_list.html', {
        'categories': categories,
        'menu_items': menu_items,
        'qr_image_base64': qr_image_base64
    })

