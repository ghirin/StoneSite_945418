from django.utils.translation import gettext_lazy as _
from django.contrib import admin
from django.utils.html import format_html
from catalog.models import (
    CallbackRequest,
    CompanyAdvantage,
    NotificationSettings,
    PartnerLogo,
    PortfolioProject,
    ProcessStep,
    Review,
    SiteSettings,
    StoneCategory,
    StoneProduct,
)


@admin.register(StoneCategory)
class StoneCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "name_en", "name_lt", "slug", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    search_fields = ("name", "name_en", "name_lt", "slug")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        (_("Основное (RU)"), {
            "fields": ("name", "slug", "short_description", "description", "sort_order", "is_active")
        }),
        (_("Перевод — English (EN)"), {
            "classes": ("collapse",),
            "fields": ('name_en', 'short_description_en', 'description_en'),
        }),
        (_("Перевод — Lietuvių (LT)"), {
            "classes": ("collapse",),
            "fields": ('name_lt', 'short_description_lt', 'description_lt'),
        }),
    )


@admin.register(StoneProduct)
class StoneProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "name_en", "name_lt", "category", "price", "unit", "in_stock", "is_featured", "is_published")
    list_filter = ("category", "application", "in_stock", "is_featured", "is_published")
    search_fields = ("sku", "name", "name_en", "name_lt", "origin_region", "color_tone")
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        (_("Основное (RU)"), {
            "fields": ("category", "sku", "name", "slug", "origin_region", "color_tone", "thickness_mm", "application", "price", "unit", "summary", "description")
        }),
        (_("Наличие и публикация"), {
            "fields": ("in_stock", "is_featured", "is_published", "sort_order")
        }),
        (_("Перевод — English (EN)"), {
            "classes": ("collapse",),
            "fields": ('name_en', 'color_tone_en', 'summary_en', 'description_en'),
        }),
        (_("Перевод — Lietuvių (LT)"), {
            "classes": ("collapse",),
            "fields": ('name_lt', 'color_tone_lt', 'summary_lt', 'description_lt'),
        }),
    )


@admin.register(CallbackRequest)
class CallbackRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
        "phone",
        "request_type",
        "status_badge",
        "product",
        "created_at",
    )
    list_filter = ("status", "request_type", "created_at")
    search_fields = ("name", "phone", "comment", "product__name", "product__sku")
    readonly_fields = ("created_at", "source_url")
    actions = [
        "mark_as_new",
        "mark_as_in_progress",
        "mark_as_completed",
        "mark_as_spam",
    ]

    STATUS_STYLES = {
        "new": ("🟢", "#064e3b", "#6ee7b7", "#10b981"),
        "in_progress": ("🔵", "#1e3a8a", "#93c5fd", "#3b82f6"),
        "completed": ("⚫", "#27272a", "#d4d4d8", "#71717a"),
        "spam": ("🔴", "#7f1d1d", "#fca5a5", "#ef4444"),
    }

    @admin.display(description=_("Статус"), ordering="status")
    def status_badge(self, obj: CallbackRequest):
        icon, bg, fg, border = self.STATUS_STYLES.get(
            obj.status, ("⚪", "#1f2937", "#e5e7eb", "#6b7280")
        )
        label = obj.get_status_display()
        return format_html(
            '<span style="display:inline-flex;align-items:center;gap:6px;'
            'padding:4px 10px;border-radius:999px;font-size:12px;font-weight:600;'
            'line-height:1.2;background:{};color:{};border:1px solid {};">'
            '<span>{}</span><span>{}</span></span>',
            bg,
            fg,
            border,
            icon,
            label,
        )

    @admin.action(description=_("Перевести в статус: Новая"))
    def mark_as_new(self, request, queryset):
        updated = queryset.update(status="new")
        self.message_user(request, f"Обновлено заявок («Новая»): {updated}")

    @admin.action(description=_("Перевести в статус: В работе"))
    def mark_as_in_progress(self, request, queryset):
        updated = queryset.update(status="in_progress")
        self.message_user(request, f"Обновлено заявок («В работе»): {updated}")

    @admin.action(description=_("Перевести в статус: Закрыта"))
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status="completed")
        self.message_user(request, f"Обновлено заявок («Закрыта»): {updated}")

    @admin.action(description=_("Перевести в статус: Спам"))
    def mark_as_spam(self, request, queryset):
        updated = queryset.update(status="spam")
        self.message_user(request, f"Обновлено заявок («Спам»): {updated}")

@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):
    list_display = ("portal_label", "notify_in_telegram", "notify_by_email", "notify_in_whatsapp", "whatsapp_recipient_phone", "updated_at")
    fieldsets = (
        (_("Общее"), {
            "fields": ("portal_label",)
        }),
        ("Telegram", {
            "fields": ("notify_in_telegram", "telegram_bot_token", "telegram_chat_id")
        }),
        ("Email", {
            "fields": ("notify_by_email", "email_recipients", "email_subject_prefix")
        }),
        ("WhatsApp", {
            "fields": ("notify_in_whatsapp", "whatsapp_recipient_phone", "whatsapp_api_url", "whatsapp_api_token", "whatsapp_phone_number_id")
        }),
    )

@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    pass

@admin.register(CompanyAdvantage)
class CompanyAdvantageAdmin(admin.ModelAdmin):
    pass

@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    pass

@admin.register(PartnerLogo)
class PartnerLogoAdmin(admin.ModelAdmin):
    pass

@admin.register(PortfolioProject)
class PortfolioProjectAdmin(admin.ModelAdmin):
    pass

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    pass
