from django.utils.translation import gettext_lazy as _
from django.utils.translation import get_language
from django.db import models
from django.urls import reverse


class SiteSettings(models.Model):
    """Настройки сайта и ключевые метрики главной страницы."""
    site_name = models.CharField(_("Название сайта"), max_length=120, default="StonePortal")
    founded_year = models.PositiveSmallIntegerField(_("Год основания"), default=2006)
    clients_count = models.CharField(_("Постоянных клиентов"), max_length=32, default="250K")
    completed_projects_count = models.CharField(_("Выполненных работ"), max_length=32, default="180+")
    reputation_years = models.CharField(_("Репутация (лет)"), max_length=32, default="25 лет")
    about_text = models.TextField(_("Текст раздела «О компании»"), blank=True)
    phone = models.CharField(_("Контактный телефон"), max_length=32, blank=True)
    email = models.EmailField(_("Контактный email"), blank=True)
    updated_at = models.DateTimeField(_("Обновлено"), auto_now=True)

    class Meta:
        verbose_name = _("Настройки сайта")
        verbose_name_plural = _("Настройки сайта")

    def __str__(self) -> str:
        return f"{self.site_name} ({self.founded_year})"


class StoneCategory(models.Model):
    """Категория декоративного и строительного камня."""
    name = models.CharField(_("Название категории"), max_length=120)
    slug = models.SlugField("Slug", max_length=140, unique=True)
    short_description = models.CharField(_("Краткое описание"), max_length=240, blank=True)
    description = models.TextField(_("Полное описание"), blank=True)
    cover_image = models.ImageField(_("Обложка"), upload_to="categories/", blank=True, null=True)
    sort_order = models.PositiveSmallIntegerField(_("Порядок вывода"), default=10)
    is_active = models.BooleanField(_("Опубликована"), default=True, db_index=True)
    is_featured = models.BooleanField(_("На главную"), default=True, db_index=True)

    name_en = models.CharField(_("Название (EN)"), max_length=120, blank=True)
    name_lt = models.CharField(_("Название (LT)"), max_length=120, blank=True)
    short_description_en = models.CharField(_("Краткое описание (EN)"), max_length=240, blank=True)
    short_description_lt = models.CharField(_("Краткое описание (LT)"), max_length=240, blank=True)
    description_en = models.TextField(_("Полное описание (EN)"), blank=True)
    description_lt = models.TextField(_("Полное описание (LT)"), blank=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = _("Категория камня")
        verbose_name_plural = _("Категории камня")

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
        SQM = "m2", _("м²")
        TON = "ton", _("тонна")
        PIECE = "pcs", _("шт.")

    class ApplicationChoices(models.TextChoices):
        FACADE = "facade", _("Фасад и цоколь")
        INTERIOR = "interior", _("Интерьер и камины")
        LANDSCAPE = "landscape", _("Ландшафт и мощение")
        UNIVERSAL = "universal", _("Универсальный")

    category = models.ForeignKey(
        StoneCategory,
        on_delete=models.PROTECT,
        related_name="products",
        verbose_name=_("Категория"),
    )
    sku = models.CharField(_("Артикул"), max_length=40, unique=True)
    name = models.CharField(_("Наименование"), max_length=180)
    slug = models.SlugField("Slug", max_length=200, unique=True)
    origin_region = models.CharField(_("Месторождение / регион"), max_length=120, blank=True)
    color_tone = models.CharField(_("Оттенок"), max_length=80, blank=True)
    thickness_mm = models.CharField(_("Толщина / фракция"), max_length=64, blank=True)
    application = models.CharField(
        _("Назначение"),
        max_length=20,
        choices=ApplicationChoices.choices,
        default=ApplicationChoices.UNIVERSAL,
        db_index=True,
    )
    price = models.DecimalField(_("Цена от"), max_digits=10, decimal_places=2, null=True, blank=True)
    unit = models.CharField(_("Единица измерения"), max_length=8, choices=UnitChoices.choices, default=UnitChoices.SQM)
    in_stock = models.BooleanField(_("В наличии"), default=True, db_index=True)
    is_featured = models.BooleanField(_("Рекомендуемый"), default=False, db_index=True)
    is_published = models.BooleanField(_("Опубликован"), default=True, db_index=True)
    summary = models.TextField(_("Краткое описание"), blank=True)
    description = models.TextField(_("Подробное описание"), blank=True)
    specs = models.JSONField(_("Характеристики"), default=dict, blank=True)
    image = models.ImageField(_("Основное фото"), upload_to="products/", blank=True, null=True)
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=100)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Обновлён"), auto_now=True)

    name_en = models.CharField(_("Наименование (EN)"), max_length=180, blank=True)
    name_lt = models.CharField(_("Наименование (LT)"), max_length=180, blank=True)
    color_tone_en = models.CharField(_("Оттенок (EN)"), max_length=120, blank=True)
    color_tone_lt = models.CharField(_("Оттенок (LT)"), max_length=120, blank=True)
    summary_en = models.TextField(_("Краткое описание (EN)"), blank=True)
    summary_lt = models.TextField(_("Краткое описание (LT)"), blank=True)
    description_en = models.TextField(_("Подробное описание (EN)"), blank=True)
    description_lt = models.TextField(_("Подробное описание (LT)"), blank=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "category", "price"]),
        ]
        verbose_name = _("Товар / Камень")
        verbose_name_plural = _("Каталог камня")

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
    image = models.ImageField(_("Фото"), upload_to="products/gallery/")
    caption = models.CharField(_("Подпись"), max_length=160, blank=True)
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=10)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("Фото галереи товара")
        verbose_name_plural = _("Галерея товара")

    def __str__(self) -> str:
        return f_("Фото: {self.product.name}")


class CompanyAdvantage(models.Model):
    """Преимущество в блоке «О компании»."""
    title = models.CharField(_("Заголовок"), max_length=140)
    description = models.TextField("Описание")
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=10)
    is_active = models.BooleanField(_("Активно"), default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("Преимущество компании")
        verbose_name_plural = _("Преимущества компании")

    def __str__(self) -> str:
        return self.title


class ProcessStep(models.Model):
    """Шаг процесса работы (01–03)."""
    title = models.CharField(_("Заголовок шага"), max_length=140)
    description = models.TextField("Описание шага")
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=10)
    is_active = models.BooleanField(_("Активен"), default=True)

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = _("Шаг работы")
        verbose_name_plural = _("Шаги работы")

    def __str__(self) -> str:
        return self.title


class PartnerLogo(models.Model):
    """Логотип партнёра / клиента."""
    name = models.CharField(_("Название"), max_length=120)
    logo = models.ImageField(_("Логотип"), upload_to="partners/", blank=True, null=True)
    website = models.URLField(_("Сайт"), blank=True)
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=10)
    is_active = models.BooleanField(_("Активен"), default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = _("Партнёр / Клиент")
        verbose_name_plural = _("Партнёры и клиенты")

    def __str__(self) -> str:
        return self.name


class PortfolioProject(models.Model):
    """Кейс выполненных работ."""
    title = models.CharField(_("Название проекта"), max_length=160)
    slug = models.SlugField("Slug", max_length=180, unique=True)
    stone_summary = models.CharField(_("Использованный камень"), max_length=200, blank=True)
    location = models.CharField(_("Локация"), max_length=140, blank=True)
    description = models.TextField(_("Описание проекта"), blank=True)
    image = models.ImageField(_("Фото проекта"), upload_to="portfolio/", blank=True, null=True)
    is_featured = models.BooleanField(_("На главную"), default=True, db_index=True)
    sort_order = models.PositiveSmallIntegerField(_("Порядок"), default=10)
    created_at = models.DateTimeField(_("Создан"), auto_now_add=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]
        verbose_name = _("Выполненный проект")
        verbose_name_plural = _("Выполненные работы")

    def __str__(self) -> str:
        return self.title


class Review(models.Model):
    """Отзыв клиента."""
    author_name = models.CharField(_("Автор"), max_length=120)
    role_or_city = models.CharField(_("Статус / город"), max_length=140, blank=True)
    avatar = models.ImageField(_("Аватар"), upload_to="reviews/", blank=True, null=True)
    text = models.TextField("Текст отзыва")
    rating = models.PositiveSmallIntegerField(_("Оценка (1–5)"), default=5)
    is_featured = models.BooleanField(_("На главную"), default=True, db_index=True)
    is_published = models.BooleanField(_("Опубликован"), default=True, db_index=True)
    created_at = models.DateTimeField(_("Дата отзыва"), auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Отзыв")
        verbose_name_plural = _("Отзывы")

    def __str__(self) -> str:
        return f"{self.author_name} ({self.rating}/5)"


class CallbackRequest(models.Model):
    """Заявка на обратный звонок / расчёт с поддержкой международных номеров."""
    class RequestType(models.TextChoices):
        CALLBACK = "callback", _("Обратный звонок")
        ESTIMATE = "estimate", _("Расчёт стоимости")
        SAMPLES = "samples", _("Заказ образцов")

    class Status(models.TextChoices):
        NEW = "new", _("Новая")
        IN_PROGRESS = "in_progress", _("В работе")
        DONE = "done", _("Обработана")
        SPAM = "spam", _("Спам")

    product = models.ForeignKey(
        StoneProduct,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="callback_requests",
        verbose_name=_("Позиция каталога"),
    )
    request_type = models.CharField(
        _("Тип заявки"),
        max_length=20,
        choices=RequestType.choices,
        default=RequestType.CALLBACK,
    )
    status = models.CharField(
        _("Статус"),
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    name = models.CharField(_("Имя"), max_length=120, blank=True)
    phone = models.CharField(_("Телефон (международный формат)"), max_length=32)
    agreed = models.BooleanField(_("Согласие на обработку"), default=True)
    comment = models.TextField(_("Комментарий"), blank=True)
    source_url = models.CharField(_("Страница отправки"), max_length=300, blank=True)
    created_at = models.DateTimeField(_("Создана"), auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Заявка клиента")
        verbose_name_plural = _("Заявки клиентов")

    def __str__(self) -> str:
        label = self.name.strip() or _("Без имени")
        return f"#{self.pk} {label} — {self.phone}"

class NotificationSettings(models.Model):
    """Настройки уведомлений о новых заявках (Telegram, Email, WhatsApp)."""
    portal_label = models.CharField(
        _("Подпись портала в уведомлении"),
        max_length=160,
        default=_("StonePortal — Натуральный и декоративный камень"),
    )
    notify_in_telegram = models.BooleanField(_("Отправлять в Telegram"), default=False)
    telegram_bot_token = models.CharField("Telegram Bot Token", max_length=200, blank=True)
    telegram_chat_id = models.CharField("Telegram Chat ID / Channel ID", max_length=80, blank=True)

    notify_by_email = models.BooleanField(_("Отправлять на Email"), default=False)
    email_recipients = models.CharField(
        _("Получатели Email (через запятую)"),
        max_length=300,
        blank=True,
        help_text=_("Например: sales@stoneportal.local, manager@stoneportal.local"),
    )
    email_subject_prefix = models.CharField(
        _("Префикс темы письма"),
        max_length=120,
        default=_("Новая заявка с сайта"),
    )

    notify_in_whatsapp = models.BooleanField(_("Отправлять в WhatsApp"), default=False)
    whatsapp_recipient_phone = models.CharField(
        _("Номер WhatsApp получателя (международный формат)"),
        max_length=32,
        blank=True,
        help_text=_("Например: +380501234567 или 380501234567"),
    )
    whatsapp_api_url = models.CharField(
        _("URL API шлюза WhatsApp"),
        max_length=300,
        blank=True,
        help_text=_("Например: https://graph.facebook.com/v21.0/<PHONE_NUMBER_ID>/messages или ваш HTTP-шлюз"),
    )
    whatsapp_api_token = models.CharField("Bearer Token / API Key WhatsApp", max_length=300, blank=True)
    whatsapp_phone_number_id = models.CharField(
        _("WhatsApp Phone Number ID (опционально)"),
        max_length=80,
        blank=True,
    )

    updated_at = models.DateTimeField(_("Обновлено"), auto_now=True)

    class Meta:
        verbose_name = _("Настройки уведомлений")
        verbose_name_plural = _("Настройки уведомлений")

    def __str__(self) -> str:
        return self.portal_label or _("Настройки уведомлений")