from django.utils.translation import get_language
from django.db import models
from django.urls import reverse


class SiteSettings(models.Model):
    """Настройки сайта и ключевые метрики главной страницы."""
    site_name = models.CharField("Название сайта", max_length=120, default="StonePortal")
    founded_year = models.PositiveSmallIntegerField("Год основания", default=2006)
    clients_count = models.CharField("Постоянных клиентов", max_length=32, default="250K")
    completed_projects_count = models.CharField("Выполненных работ", max_length=32, default="180+")
    reputation_years = models.CharField("Репутация (лет)", max_length=32, default="25 лет")
    about_text = models.TextField("Текст раздела «О компании»", blank=True)
    phone = models.CharField("Контактный телефон", max_length=32, blank=True)
    email = models.EmailField("Контактный email", blank=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Настройки сайта"
        verbose_name_plural = "Настройки сайта"

    def __str__(self) -> str:
        return f"{self.site_name} ({self.founded_year})"


class StoneCategory(models.Model):
    """Категория декоративного и строительного камня."""
    name = models.CharField("Название категории", max_length=120)
    slug = models.SlugField("Slug", max_length=140, unique=True)
    short_description = models.CharField("Краткое описание", max_length=240, blank=True)
    description = models.TextField("Полное описание", blank=True)
    cover_image = models.ImageField("Обложка", upload_to="categories/", blank=True, null=True)
    sort_order = models.PositiveSmallIntegerField("Порядок вывода", default=10)
    is_active = models.BooleanField("Опубликована", default=True, db_index=True)
    is_featured = models.BooleanField("На главную", default=True, db_index=True)

    name_en = models.CharField("Название (EN)", max_length=120, blank=True)
    name_lt = models.CharField("Название (LT)", max_length=120, blank=True)
    short_description_en = models.CharField("Краткое описание (EN)", max_length=240, blank=True)
    short_description_lt = models.CharField("Краткое описание (LT)", max_length=240, blank=True)
    description_en = models.TextField("Полное описание (EN)", blank=True)
    description_lt = models.TextField("Полное описание (LT)", blank=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Категория камня"
        verbose_name_plural = "Категории камня"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("catalog:category_detail", kwargs={"slug": self.slug})

    def _lang(self) -> str:
        return (get_language() or "ru").lower()

    def get_name(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and self.name_en:
            return self.name_en
        if lang.startswith("lt") and self.name_lt:
            return self.name_lt
        return self.name

    def get_short_description(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and getattr(self, "short_description_en", ""):
            return self.short_description_en
        if lang.startswith("lt") and getattr(self, "short_description_lt", ""):
            return self.short_description_lt
        return getattr(self, "short_description", "")

    def get_description(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and self.description_en:
            return self.description_en
        if lang.startswith("lt") and self.description_lt:
            return self.description_lt
        return self.description


class StoneProduct(models.Model):
    """Позиция камня / материала в каталоге."""
    class UnitChoices(models.TextChoices):
        SQM = "m2", "м²"
        TON = "ton", "тонна"
        PIECE = "pcs", "шт."

    class ApplicationChoices(models.TextChoices):
        FACADE = "facade", "Фасад и цоколь"
        INTERIOR = "interior", "Интерьер и камины"
        LANDSCAPE = "landscape", "Ландшафт и мощение"
        UNIVERSAL = "universal", "Универсальный"

    category = models.ForeignKey(
        StoneCategory,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name="Категория",
    )
    sku = models.CharField("Артикул", max_length=40, unique=True)
    name = models.CharField("Наименование", max_length=180)
    slug = models.SlugField("Slug", max_length=200, unique=True)
    origin_region = models.CharField("Месторождение / регион", max_length=120, blank=True)
    color_tone = models.CharField("Оттенок", max_length=80, blank=True)
    thickness_mm = models.CharField("Толщина / фракция", max_length=64, blank=True)
    application = models.CharField(
        "Назначение",
        max_length=20,
        choices=ApplicationChoices.choices,
        default=ApplicationChoices.UNIVERSAL,
        db_index=True,
    )
    price = models.DecimalField("Цена от", max_digits=10, decimal_places=2, null=True, blank=True)
    unit = models.CharField("Единица измерения", max_length=8, choices=UnitChoices.choices, default=UnitChoices.SQM)
    in_stock = models.BooleanField("В наличии", default=True, db_index=True)
    is_featured = models.BooleanField("Рекомендуемый", default=False, db_index=True)
    is_published = models.BooleanField("Опубликован", default=True, db_index=True)
    summary = models.TextField("Краткое описание", blank=True)
    description = models.TextField("Подробное описание", blank=True)
    specs = models.JSONField("Характеристики", default=dict, blank=True)
    image = models.ImageField("Основное фото", upload_to="products/", blank=True, null=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=100)
    created_at = models.DateTimeField("Создан", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлён", auto_now=True)

    name_en = models.CharField("Наименование (EN)", max_length=180, blank=True)
    name_lt = models.CharField("Наименование (LT)", max_length=180, blank=True)
    color_tone_en = models.CharField("Оттенок (EN)", max_length=120, blank=True)
    color_tone_lt = models.CharField("Оттенок (LT)", max_length=120, blank=True)
    summary_en = models.TextField("Краткое описание (EN)", blank=True)
    summary_lt = models.TextField("Краткое описание (LT)", blank=True)
    description_en = models.TextField("Подробное описание (EN)", blank=True)
    description_lt = models.TextField("Подробное описание (LT)", blank=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "category", "price"]),
        ]
        verbose_name = "Товар / Камень"
        verbose_name_plural = "Каталог камня"

    def __str__(self) -> str:
        return f"[{self.sku}] {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("catalog:product_detail", kwargs={"slug": self.slug})

    def _lang(self) -> str:
        return (get_language() or "ru").lower()

    def get_name(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and self.name_en:
            return self.name_en
        if lang.startswith("lt") and self.name_lt:
            return self.name_lt
        return self.name

    def get_color_tone(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and getattr(self, "color_tone_en", ""):
            return self.color_tone_en
        if lang.startswith("lt") and getattr(self, "color_tone_lt", ""):
            return self.color_tone_lt
        return getattr(self, "color_tone", "")

    def get_summary(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and getattr(self, "summary_en", ""):
            return self.summary_en
        if lang.startswith("lt") and getattr(self, "summary_lt", ""):
            return self.summary_lt
        return getattr(self, "summary", "")

    def get_description(self) -> str:
        lang = self._lang()
        if lang.startswith("en") and self.description_en:
            return self.description_en
        if lang.startswith("lt") and self.description_lt:
            return self.description_lt
        return self.description


class ProductImage(models.Model):
    """Дополнительные фото товара."""
    product = models.ForeignKey(StoneProduct, on_delete=models.CASCADE, related_name="images", verbose_name="Товар")
    image = models.ImageField("Фото", upload_to="products/gallery/")
    caption = models.CharField("Подпись", max_length=160, blank=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=10)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "Фото галереи товара"
        verbose_name_plural = "Галерея товара"

    def __str__(self) -> str:
        return f"Фото: {self.product.name}"


class CompanyAdvantage(models.Model):
    """Преимущество в блоке «О компании»."""
    title = models.CharField("Заголовок", max_length=140)
    description = models.TextField("Описание")
    sort_order = models.PositiveSmallIntegerField("Порядок", default=10)
    is_active = models.BooleanField("Активно", default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "Преимущество компании"
        verbose_name_plural = "Преимущества компании"

    def __str__(self) -> str:
        return self.title


class ProcessStep(models.Model):
    """Шаг процесса работы (01–03)."""
    title = models.CharField("Заголовок шага", max_length=140)
    description = models.TextField("Описание шага")
    sort_order = models.PositiveSmallIntegerField("Порядок", default=10)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "Шаг работы"
        verbose_name_plural = "Шаги работы"

    def __str__(self) -> str:
        return self.title


class PartnerLogo(models.Model):
    """Логотип партнёра / клиента."""
    name = models.CharField("Название", max_length=120)
    logo = models.ImageField("Логотип", upload_to="partners/", blank=True, null=True)
    website = models.URLField("Сайт", blank=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=10)
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Партнёр / Клиент"
        verbose_name_plural = "Партнёры и клиенты"

    def __str__(self) -> str:
        return self.name


class PortfolioProject(models.Model):
    """Кейс выполненных работ."""
    title = models.CharField("Название проекта", max_length=160)
    slug = models.SlugField("Slug", max_length=180, unique=True)
    stone_summary = models.CharField("Использованный камень", max_length=200, blank=True)
    location = models.CharField("Локация", max_length=140, blank=True)
    description = models.TextField("Описание проекта", blank=True)
    image = models.ImageField("Фото проекта", upload_to="portfolio/", blank=True, null=True)
    is_featured = models.BooleanField("На главную", default=True, db_index=True)
    sort_order = models.PositiveSmallIntegerField("Порядок", default=10)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        verbose_name = "Выполненный проект"
        verbose_name_plural = "Выполненные работы"

    def __str__(self) -> str:
        return self.title


class Review(models.Model):
    """Отзыв клиента."""
    author_name = models.CharField("Автор", max_length=120)
    role_or_city = models.CharField("Статус / город", max_length=140, blank=True)
    avatar = models.ImageField("Аватар", upload_to="reviews/", blank=True, null=True)
    text = models.TextField("Текст отзыва")
    rating = models.PositiveSmallIntegerField("Оценка (1–5)", default=5)
    is_featured = models.BooleanField("На главную", default=True, db_index=True)
    is_published = models.BooleanField("Опубликован", default=True, db_index=True)
    created_at = models.DateTimeField("Дата отзыва", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self) -> str:
        return f"{self.author_name} ({self.rating}/5)"


class CallbackRequest(models.Model):
    """Заявка на обратный звонок / расчёт с поддержкой международных номеров."""
    class RequestType(models.TextChoices):
        CALLBACK = "callback", "Обратный звонок"
        ESTIMATE = "estimate", "Расчёт стоимости"
        SAMPLES = "samples", "Заказ образцов"

    class Status(models.TextChoices):
        NEW = "new", "Новая"
        IN_PROGRESS = "in_progress", "В работе"
        DONE = "done", "Обработана"
        SPAM = "spam", "Спам"

    product = models.ForeignKey(
        StoneProduct,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="callback_requests",
        verbose_name="Позиция каталога",
    )
    request_type = models.CharField(
        "Тип заявки",
        max_length=20,
        choices=RequestType.choices,
        default=RequestType.CALLBACK,
    )
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    name = models.CharField("Имя", max_length=120, blank=True)
    phone = models.CharField("Телефон (международный формат)", max_length=32)
    agreed = models.BooleanField("Согласие на обработку", default=True)
    comment = models.TextField("Комментарий", blank=True)
    source_url = models.CharField("Страница отправки", max_length=300, blank=True)
    created_at = models.DateTimeField("Создана", auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Заявка клиента"
        verbose_name_plural = "Заявки клиентов"

    def __str__(self) -> str:
        label = self.name.strip() or "Без имени"
        return f"#{self.pk} {label} — {self.phone}"

class NotificationSettings(models.Model):
    """Настройки уведомлений о новых заявках (Telegram, Email, WhatsApp)."""
    portal_label = models.CharField(
        "Подпись портала в уведомлении",
        max_length=160,
        default="StonePortal — Натуральный и декоративный камень",
    )
    notify_in_telegram = models.BooleanField("Отправлять в Telegram", default=False)
    telegram_bot_token = models.CharField("Telegram Bot Token", max_length=200, blank=True)
    telegram_chat_id = models.CharField("Telegram Chat ID / Channel ID", max_length=80, blank=True)

    notify_by_email = models.BooleanField("Отправлять на Email", default=False)
    email_recipients = models.CharField(
        "Получатели Email (через запятую)",
        max_length=300,
        blank=True,
        help_text="Например: sales@stoneportal.local, manager@stoneportal.local",
    )
    email_subject_prefix = models.CharField(
        "Префикс темы письма",
        max_length=120,
        default="Новая заявка с сайта",
    )

    notify_in_whatsapp = models.BooleanField("Отправлять в WhatsApp", default=False)
    whatsapp_recipient_phone = models.CharField(
        "Номер WhatsApp получателя (международный формат)",
        max_length=32,
        blank=True,
        help_text="Например: +380501234567 или 380501234567",
    )
    whatsapp_api_url = models.CharField(
        "URL API шлюза WhatsApp",
        max_length=300,
        blank=True,
        help_text="Например: https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/messages или ваш HTTP-шлюз",
    )
    whatsapp_api_token = models.CharField("Bearer Token / API Key WhatsApp", max_length=300, blank=True)
    whatsapp_phone_number_id = models.CharField(
        "WhatsApp Phone Number ID (опционально)",
        max_length=80,
        blank=True,
    )

    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Настройки уведомлений"
        verbose_name_plural = "Настройки уведомлений"

    def __str__(self) -> str:
        return self.portal_label or "Настройки уведомлений"