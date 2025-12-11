from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.db import transaction
from decimal import Decimal
from io import BytesIO
from random import choice, randint, uniform
from PIL import Image, ImageDraw, ImageFont
try:
    from faker import Faker
except ImportError:
    Faker = None

from catalog.models import Category, Product
from django.utils.text import slugify

# Categorías típicas de ropa
CATEGORY_NAMES = [
    "Camisetas", "Pantalones", "Sudaderas", "Chaquetas", "Abrigos",
    "Vestidos", "Faldas", "Zapatos", "Zapatillas", "Camisas",
    "Ropa deportiva", "Accesorios", "Cinturones", "Gorras", "Bolsos"
]

ADJECTIVES = [
    "Básico", "Premium", "Clásico", "Moderno", "Oversize",
    "Slim", "Ligero", "Térmico", "Transpirable", "Casual",
    "Vintage", "Elástico", "Suave", "Acolchado", "Impermeable"
]

COLORS = [
    "Blanco", "Negro", "Gris", "Azul", "Rojo",
    "Verde", "Beige", "Marrón", "Amarillo", "Rosa",
    "Navy", "Burdeos", "Oliva", "Carbón", "Crema"
]

SIZES = ["XS", "S", "M", "L", "XL", "XXL"]


def fallback_paragraph():
    pool = [
        "Calidad y comodidad para tu día a día.",
        "Diseño pensado para combinar con todo.",
        "Tejido suave y resistente al uso.",
        "Ideal para cualquier ocasión.",
        "Ajuste cómodo y versátil.",
        "Corte moderno con toque clásico.",
        "Materiales seleccionados para durar.",
        "Detalles que marcan la diferencia.",
        "Perfecto para todas las temporadas.",
        "Crea tu propio estilo sin esfuerzo.",
    ]
    # 3 frases unidas en un párrafo
    from random import sample
    return " ".join(sample(pool, k=3))


def generate_image_bytes(text: str, size=(600, 600), bg=None) -> bytes:
    """
    Genera una imagen PNG simple en memoria con fondo liso y el nombre del producto.
    No requiere fuentes del sistema: usa la fuente por defecto de PIL.
    """
    if bg is None:
        # Fondo aleatorio dentro de una paleta suave
        bg = (randint(100, 230), randint(100, 230), randint(100, 230))
    img = Image.new("RGB", size, color=bg)
    draw = ImageDraw.Draw(img)

    def _measure(draw, text, font):
        # Compatibilidad con Pillow >=10: usar textbbox en lugar de textsize
        bbox = draw.textbbox((0, 0), text, font=font)
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])

    # Intento de fuente "decente", si falla usa la por defecto
    try:
        # Si tienes una fuente ttf local, puedes poner su ruta aquí
        font = ImageFont.load_default()
    except Exception:
        font = ImageFont.load_default()

    # Centrar el texto en la imagen (dividimos por líneas si es largo)
    lines = []
    words = text.split()
    line = ""
    for w in words:
        if len(line + " " + w) < 18:
            line = (line + " " + w).strip()
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    # Ajuste: máximo 3 líneas
    lines = lines[:3]

    # Calcular posición
    w_total = 0
    h_total = 0
    line_heights = []
    for ln in lines:
        w, h = _measure(draw, ln, font)
        w_total = max(w_total, w)
        line_heights.append(h)
        h_total += h + 6
    x = (size[0] - w_total) // 2
    y = (size[1] - h_total) // 2

    # Dibujar texto en color oscuro
    for ln in lines:
        w, h = _measure(draw, ln, font)
        draw.text((x + (w_total - w) // 2, y), ln, fill=(30, 30, 30), font=font)
        y += h + 6

    # Volcar a bytes
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class Command(BaseCommand):
    help = "Genera datos de prueba: categorías e items de producto con imágenes opcionales."

    def add_arguments(self, parser):
        parser.add_argument("--products", type=int, default=100, help="Número de productos a crear (por defecto 100)")
        parser.add_argument("--no-images", action="store_true", help="No generar imágenes (por defecto se generan)")
        parser.add_argument("--fresh", action="store_true", help="Borra primero productos y categorías existentes")

    @transaction.atomic
    def handle(self, *args, **options):
        fake = Faker("es_ES") if Faker else None
        if fake is None:
            self.stdout.write(self.style.WARNING("Faker no está instalado. Usaré descripciones de fallback. Ejecuta `pip install Faker` para descripciones más variadas."))
        total_products = options["products"]
        with_images = not options["no_images"]
        fresh = options["fresh"]

        if fresh:
            self.stdout.write(self.style.WARNING("Borrando productos y categorías existentes..."))
            Product.objects.all().delete()
            # Solo se borran categorías si no hay productos (por PROTECT no se puede si hay relaciones)
            Category.objects.all().delete()

        # Crear/recuperar categorías resolviendo por slug para evitar colisiones únicas
        cats = []
        for name in CATEGORY_NAMES:
            base_slug = slugify(name)
            slug = base_slug
            i = 2
            # Si ya existe una categoría con este slug, reutilízala; en último caso, busca un slug libre
            existing = Category.objects.filter(slug=slug).first()
            if existing:
                cat = existing
            else:
                # En caso extremo de colisiones, crear sufijos -2, -3, ...
                while Category.objects.filter(slug=slug).exists():
                    slug = f"{base_slug}-{i}"
                    i += 1
                cat, _ = Category.objects.get_or_create(slug=slug, defaults={"name": name})
            cats.append(cat)

        created = 0
        for _ in range(total_products):
            cat = choice(cats)
            name = f"{choice(COLORS)} {choice(ADJECTIVES)} {choice(['Camiseta','Pantalón','Sudadera','Chaqueta','Vestido','Camisa'])} {choice(SIZES)}"
            description = fake.paragraph(nb_sentences=3) if fake else fallback_paragraph()
            price = Decimal(uniform(5, 120)).quantize(Decimal("0.01"))
            stock = randint(0, 50)
            is_active = True

            p = Product(
                category=cat,
                name=name,
                description=description,
                price=price,
                stock=stock,
                is_active=is_active,
            )
            p.save()  # Necesario para tener PK antes de asignar imagen

            if with_images:
                # Genera imagen y la asigna a ImageField
                img_bytes = generate_image_bytes(text=name)
                filename = f"{p.slug or p.pk}.png"
                p.image.save(filename, ContentFile(img_bytes), save=True)

            created += 1

        self.stdout.write(self.style.SUCCESS(f"¡Listo! {created} productos creados en {len(cats)} categorías."))
        if with_images:
            self.stdout.write(self.style.SUCCESS("Imágenes generadas en MEDIA_ROOT/products/"))