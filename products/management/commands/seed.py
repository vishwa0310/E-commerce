import io

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

from categories.models import Category
from products.models import Product, Tag

DATA = {
    "Electronics": [
        ("Wireless Headphones", 1999, 25, "#0d6efd"),
        ("Smart Watch", 2999, 15, "#6610f2"),
        ("Bluetooth Speaker", 1499, 30, "#0dcaf0"),
        ("Power Bank 10000mAh", 999, 50, "#198754"),
    ],
    "Fashion": [
        ("Cotton T-Shirt", 499, 100, "#fd7e14"),
        ("Denim Jeans", 1299, 40, "#212529"),
        ("Running Shoes", 2499, 20, "#dc3545"),
    ],
    "Home & Kitchen": [
        ("Steel Water Bottle", 399, 80, "#20c997"),
        ("Non-stick Pan", 899, 35, "#d63384"),
        ("LED Table Lamp", 699, 3, "#ffc107"),
    ],
}


def make_image(text, color):
    img = Image.new("RGB", (600, 450), color)
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=44)
    words, lines, line = text.split(), [], ""
    for w in words:
        test = (line + " " + w).strip()
        if draw.textlength(test, font=font) > 520 and line:
            lines.append(line)
            line = w
        else:
            line = test
    lines.append(line)
    y = 225 - len(lines) * 30
    for ln in lines:
        w = draw.textlength(ln, font=font)
        draw.text(((600 - w) / 2, y), ln, fill="white", font=font)
        y += 60
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Create sample categories, products and images"

    def handle(self, *args, **options):
        sale = Tag.objects.get_or_create(name="Popular")[0]
        created = 0
        for cat_name, items in DATA.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            for name, price, stock, color in items:
                product, is_new = Product.objects.get_or_create(
                    name=name,
                    defaults={
                        "category": category, "price": price, "stock": stock,
                        "description": f"{name} - sample product for testing the store.",
                    },
                )
                if is_new:
                    product.image.save(f"{product.slug}.jpg", make_image(name, color), save=True)
                    product.tags.add(sale)
                    created += 1
        self.stdout.write(self.style.SUCCESS(f"Done. {created} new product(s) created."))