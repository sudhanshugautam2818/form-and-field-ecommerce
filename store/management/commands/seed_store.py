from django.core.management.base import BaseCommand
from store.models import Product

PRODUCTS = [
    ("Sunday ceramic vase", "home", "Home", "A softly sculpted stoneware vase with a tactile matte finish. Made to hold a few stems, or stand beautifully on its own.", "68.00", "◒", True, 18),
    ("The daily carry tote", "daily-carry-tote", "Accessories", "A roomy everyday tote in sturdy natural cotton canvas, with a deep inside pocket and comfortable shoulder straps.", "42.00", "▱", True, 32),
    ("Slow morning cup", "slow-morning-cup", "Kitchen", "Hand-finished ceramic with a rounded handle and a generous 12 oz capacity. Each cup has its own subtle variation.", "28.00", "☕", True, 24),
    ("Little rituals candle", "little-rituals-candle", "Wellness", "A clean-burning soy candle with notes of cedar, fig, and a little bit of quiet. Poured by hand in a reusable glass vessel.", "36.00", "◉", True, 15),
    ("Field notes journal", "field-notes-journal", "Accessories", "An everyday companion for thoughts, lists, and the things you want to remember. Recycled paper, lay-flat binding, good to hold.", "24.00", "▤", False, 40),
    ("Soft edges throw", "soft-edges-throw", "Home", "A lightweight cotton throw with a relaxed woven texture. Equally at home on the sofa or wrapped around your shoulders.", "84.00", "▰", False, 12),
    ("Little wooden tray", "little-wooden-tray", "Home", "A solid ash catch-all for keys, jewelry, and pocket-sized odds and ends. Sanded smooth and finished with natural oil.", "32.00", "⌑", False, 20),
    ("Weekend water bottle", "weekend-water-bottle", "Accessories", "Double-wall insulated stainless steel keeps your drink just right for hours. A practical shape with a satisfying powder-coated feel.", "48.00", "◉", False, 26),
]

class Command(BaseCommand):
    help = "Add a starter collection to an empty store database."

    def handle(self, *args, **options):
        for name, slug, category, description, price, emoji, featured, stock in PRODUCTS:
            Product.objects.get_or_create(slug=slug, defaults={"name": name, "category": category, "description": description, "price": price, "emoji": emoji, "featured": featured, "stock": stock})
        self.stdout.write(self.style.SUCCESS(f"Store ready with {Product.objects.count()} products."))
