import shutil
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from catalog.models import StoneCategory, StoneProduct


class Command(BaseCommand):
    help = "Добавляет сорта мрамора и гранита с привязкой фотографий из static/img/"

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        products_media_dir = media_root / "products"
        products_media_dir.mkdir(parents=True, exist_ok=True)

        static_img_dir = Path(settings.BASE_DIR) / "static" / "img"
        fallback_candidates = [
            static_img_dir / "hero-stone.jpg",
            static_img_dir / "about-horizontal.jpg",
            static_img_dir / "project-304.jpg",
            static_img_dir / "project-208.jpg",
            static_img_dir / "project-506.jpg",
        ]
        if not any(p.exists() for p in fallback_candidates):
            source_dir = static_img_dir / "source"
            if source_dir.exists():
                fallback_candidates = sorted(source_dir.glob("*.jpg"))[:6]

        available_imgs = [p for p in fallback_candidates if p.exists()]

        def attach_image(product: StoneProduct, idx: int) -> None:
            if not available_imgs:
                return
            src = available_imgs[idx % len(available_imgs)]
            dst_name = f"{product.slug}{src.suffix.lower()}"
            dst_path = products_media_dir / dst_name
            shutil.copy2(src, dst_path)
            rel_path = f"products/{dst_name}"
            if product.image != rel_path:
                product.image = rel_path
                product.save(update_fields=["image"])

        marble_cat, _ = StoneCategory.objects.get_or_create(
            slug="mramor",
            defaults={
                "name": "Мрамор",
                "short_description": "Натуральный мрамор для интерьеров, столешниц и облицовки",
                "description": "Сорта мрамора с выразительными прожилками и благородной фактурой для премиальных пространств.",
                "sort_order": 3,
                "is_active": True,
                "is_featured": True,
            },
        )

        granite_cat, _ = StoneCategory.objects.get_or_create(
            slug="granit",
            defaults={
                "name": "Гранит",
                "short_description": "Высокопрочный гранит для фасадов, ступеней и мощения",
                "description": "Плотные и износостойкие сорта гранита для внутренних и уличных проектов.",
                "sort_order": 2,
                "is_active": True,
                "is_featured": True,
            },
        )

        items = [
            # Мрамор
            {
                "category": marble_cat,
                "sku": "MRB-001",
                "name": "Calacatta Oro",
                "slug": "calacatta-oro",
                "origin_region": "Италия",
                "color_tone": "Белый с золотыми и серыми прожилками",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.INTERIOR,
                "price": Decimal("880.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": True,
                "summary": "Элитный белый итальянский мрамор с выразительными золотистыми и серыми прожилками.",
                "description": "Отлично подходит для интерьеров, столешниц, островов и акцентной облицовки стен.",
                "specs": {"Порода": "Мрамор", "Отделка": "Полированная", "Регион": "Италия"},
                "sort_order": 10,
            },
            {
                "category": marble_cat,
                "sku": "MRB-002",
                "name": "Nero Marquina",
                "slug": "nero-marquina",
                "origin_region": "Испания",
                "color_tone": "Глубокий чёрный с белыми прожилками",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.INTERIOR,
                "price": Decimal("690.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": True,
                "summary": "Глубокий чёрный испанский мрамор с контрастными белыми прожилками.",
                "description": "Создаёт выразительный контрастный акцент в интерьере, порталах и деталях отделки.",
                "specs": {"Порода": "Мрамор", "Отделка": "Полированная", "Регион": "Испания"},
                "sort_order": 20,
            },
            {
                "category": marble_cat,
                "sku": "MRB-003",
                "name": "Carrara Bianco",
                "slug": "carrara-bianco",
                "origin_region": "Каррара, Италия",
                "color_tone": "Бело-серый",
                "thickness_mm": "20 мм",
                "application": StoneProduct.ApplicationChoices.INTERIOR,
                "price": Decimal("550.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": False,
                "summary": "Классический итальянский мрамор из региона Каррара с мягким рисунком.",
                "description": "Универсальный светлый мрамор для ванных комнат, полов и спокойных интерьеров.",
                "specs": {"Порода": "Мрамор", "Отделка": "Полированная / матовая", "Регион": "Италия"},
                "sort_order": 30,
            },
            {
                "category": marble_cat,
                "sku": "MRB-004",
                "name": "Emperador Dark",
                "slug": "emperador-dark",
                "origin_region": "Испания",
                "color_tone": "Тёмно-коричневый",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.INTERIOR,
                "price": Decimal("620.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": False,
                "summary": "Насыщенный коричневый мрамор с тонкими светлыми прожилками.",
                "description": "Придаёт пространству тёплый тон, хорошо сочетается с деревом и латунной фурнитурой.",
                "specs": {"Порода": "Мрамор", "Отделка": "Полированная", "Регион": "Испания"},
                "sort_order": 40,
            },
            # Гранит
            {
                "category": granite_cat,
                "sku": "GRN-002",
                "name": "Black Galaxy",
                "slug": "black-galaxy",
                "origin_region": "Индия",
                "color_tone": "Чёрный с золотистыми вкраплениями",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.UNIVERSAL,
                "price": Decimal("480.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": True,
                "summary": "Прочный чёрный гранит с мелкими золотистыми кристаллами.",
                "description": "Устойчив к истиранию, влаге и нагрузкам — подходит для столешниц, лестниц и зон с высокой проходимостью.",
                "specs": {"Порода": "Гранит", "Отделка": "Полированная", "Регион": "Индия"},
                "sort_order": 10,
            },
            {
                "category": granite_cat,
                "sku": "GRN-003",
                "name": "Impala Black",
                "slug": "impala-black",
                "origin_region": "ЮАР",
                "color_tone": "Тёмно-серый / графитовый",
                "thickness_mm": "30–50 мм",
                "application": StoneProduct.ApplicationChoices.FACADE,
                "price": Decimal("420.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": True,
                "summary": "Строгий мелкозернистый гранит с ровной однородной структурой.",
                "description": "Подходит для цоколей, фасадов, ступеней и архитектурных элементов.",
                "specs": {"Порода": "Гранит", "Отделка": "Термообработанная / полированная", "Регион": "ЮАР"},
                "sort_order": 20,
            },
            {
                "category": granite_cat,
                "sku": "GRN-004",
                "name": "Paradiso Classico",
                "slug": "paradiso-classico",
                "origin_region": "Индия",
                "color_tone": "Серо-розовый с волнистым рисунком",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.UNIVERSAL,
                "price": Decimal("510.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": False,
                "summary": "Гранит с выразительным волновым узором в серо-розовых и тёмных тонах.",
                "description": "Применяется в облицовке, столешницах и декоративных элементах.",
                "specs": {"Порода": "Гранит", "Отделка": "Полированная", "Регион": "Индия"},
                "sort_order": 30,
            },
            {
                "category": granite_cat,
                "sku": "GRN-005",
                "name": "Kashmir White",
                "slug": "kashmir-white",
                "origin_region": "Индия",
                "color_tone": "Светло-серый с бордовыми вкраплениями",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.INTERIOR,
                "price": Decimal("460.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "is_featured": False,
                "summary": "Светлый индийский гранит с деликатной текстурой и бордовыми точками.",
                "description": "Сочетает прочность гранита и светлую палитру для кухонных поверхностей и облицовки.",
                "specs": {"Порода": "Гранит", "Отделка": "Полированная", "Регион": "Индия"},
                "sort_order": 40,
            },
        ]

        for idx, data in enumerate(items):
            defaults = {k: v for k, v in data.items() if k != "slug"}
            defaults["is_published"] = True
            defaults["in_stock"] = True
            product, _ = StoneProduct.objects.update_or_create(slug=data["slug"], defaults=defaults)
            attach_image(product, idx)

        self.stdout.write(self.style.SUCCESS(f"Добавлено/обновлено позиций: {len(items)} (фото найдено: {len(available_imgs)})"))