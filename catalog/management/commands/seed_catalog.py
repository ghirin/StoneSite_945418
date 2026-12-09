from decimal import Decimal
from django.core.management.base import BaseCommand
from catalog.models import (
    CompanyAdvantage,
    PartnerLogo,
    PortfolioProject,
    ProcessStep,
    Review,
    SiteSettings,
    StoneCategory,
    StoneProduct,
)


class Command(BaseCommand):
    help = "Заполняет базу базовыми категориями камня, товарами и CMS-данными"

    def handle(self, *args, **options):
        SiteSettings.objects.get_or_create(
            pk=1,
            defaults={
                "site_name": "StonePortal",
                "founded_year": 2006,
                "clients_count": "250K",
                "completed_projects_count": "180+",
                "reputation_years": "25 лет",
                "about_text": "Поставки натурального и декоративного камня для фасадов, интерьеров и ландшафта.",
            },
        )

        categories_data = [
            ("Плитняк", "plitnyak", 1),
            ("Гранит", "granit", 2),
            ("Мрамор", "mramor", 3),
            ("Валуны", "valuny", 4),
            ("Галька", "galka", 5),
            ("Песчаник", "peschanik", 6),
        ]

        created_cats = {}
        for name, slug, order in categories_data:
            cat, _ = StoneCategory.objects.get_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "short_description": f"Натуральный камень в категории «{name}»",
                    "sort_order": order,
                    "is_active": True,
                    "is_featured": True,
                },
            )
            created_cats[slug] = cat

        granit = created_cats["granit"]
        StoneProduct.objects.get_or_create(
            slug="granit-gabbro-polirovannyy",
            defaults={
                "category": granit,
                "sku": "GRN-001",
                "name": "Гранит габбро полированный",
                "origin_region": "Житомирский регион",
                "color_tone": "Тёмно-графитовый",
                "thickness_mm": "20–30 мм",
                "application": StoneProduct.ApplicationChoices.UNIVERSAL,
                "price": Decimal("45.00"),
                "unit": StoneProduct.UnitChoices.SQM,
                "in_stock": True,
                "is_featured": True,
                "is_published": True,
                "summary": "Плотный природный гранит для облицовки, ступеней и столешниц.",
                "description": "Подходит для внутренних и наружных работ, устойчив к перепадам температур и истиранию.",
            },
        )

        if not CompanyAdvantage.objects.exists():
            CompanyAdvantage.objects.bulk_create([
                CompanyAdvantage(title="Прямые поставки", description="Работаем напрямую с карьерами и проверенными производителями.", sort_order=1),
                CompanyAdvantage(title="Контроль качества", description="Отбираем партии по геометрии, фактуре и прочности.", sort_order=2),
            ])

        if not ProcessStep.objects.exists():
            ProcessStep.objects.bulk_create([
                ProcessStep(title="Консультация и выбор", description="Подбираем породу, толщину и объём под задачу.", sort_order=1),
                ProcessStep(title="Расчёт и доставка", description="Формируем смету и организуем отправку на объект.", sort_order=2),
                ProcessStep(title="Сопровождение", description="Консультируем на всех этапах укладки и ухода.", sort_order=3),
            ])

        if not PartnerLogo.objects.exists():
            PartnerLogo.objects.bulk_create([
                PartnerLogo(name="Nordic Stone", sort_order=1),
                PartnerLogo(name="Baltic Facade", sort_order=2),
                PartnerLogo(name="LithStone", sort_order=3),
                PartnerLogo(name="Karpaty Quarry", sort_order=4),
            ])

        if not PortfolioProject.objects.exists():
            PortfolioProject.objects.bulk_create([
                PortfolioProject(title="Проект №304", slug="proekt-304", stone_summary="Гранит и плитняк", is_featured=True, sort_order=1),
                PortfolioProject(title="Проект №208", slug="proekt-208", stone_summary="Натуральный песчаник", is_featured=True, sort_order=2),
                PortfolioProject(title="Проект №506", slug="proekt-506", stone_summary="Мрамор и галька", is_featured=True, sort_order=3),
            ])

        if not Review.objects.exists():
            Review.objects.create(
                author_name="Статенина Юлия",
                role_or_city="Частный заказчик",
                text="Отличный выбор камня и понятная помощь при подборе под проект.",
                rating=5,
                is_featured=True,
                is_published=True,
            )

        self.stdout.write(self.style.SUCCESS("Стартовые данные успешно добавлены."))