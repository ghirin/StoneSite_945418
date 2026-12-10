from django.utils.html import format_html
from django.contrib import admin
from .models import (
    CallbackRequest,
    CompanyAdvantage,
    PartnerLogo,
    PortfolioProject,
    ProcessStep,
    ProductImage,
    Review,
    NotificationSettings,
    SiteSettings,
    StoneCategory,
    StoneProduct,
)


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ("site_name", "founded_year", "clients_count", "completed_projects_count", "reputation_years", "updated_at")


@admin.register(StoneCategory)
class StoneCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order", "is_featured", "is_active")
    list_editable = ("sort_order", "is_featured", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")


@admin.register(StoneProduct)
class StoneProductAdmin(admin.ModelAdmin):
    list_display = ("sku", "name", "category", "application", "price", "unit", "in_stock", "is_featured", "is_published")
    list_filter = ("category", "application", "in_stock", "is_featured", "is_published")
    list_editable = ("price", "in_stock", "is_featured", "is_published")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("sku", "name", "origin_region", "color_tone")
    inlines = [ProductImageInline]


@admin.register(CompanyAdvantage)
class CompanyAdvantageAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")


@admin.register(ProcessStep)
class ProcessStepAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")


@admin.register(PartnerLogo)
class PartnerLogoAdmin(admin.ModelAdmin):
    list_display = ("name", "website", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")


@admin.register(PortfolioProject)
class PortfolioProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "stone_summary", "location", "is_featured", "sort_order")
    list_editable = ("is_featured", "sort_order")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "stone_summary", "location")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author_name", "role_or_city", "rating", "is_featured", "is_published", "created_at")
    list_filter = ("rating", "is_featured", "is_published")
    list_editable = ("is_featured", "is_published")
    search_fields = ("author_name", "text")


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

    @admin.display(description="Статус", ordering="status")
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

    @admin.action(description="Перевести в статус: Новая")
    def mark_as_new(self, request, queryset):
        updated = queryset.update(status="new")
        self.message_user(request, f"Обновлено заявок («Новая»): {updated}")

    @admin.action(description="Перевести в статус: В работе")
    def mark_as_in_progress(self, request, queryset):
        updated = queryset.update(status="in_progress")
        self.message_user(request, f"Обновлено заявок («В работе»): {updated}")

    @admin.action(description="Перевести в статус: Закрыта")
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status="completed")
        self.message_user(request, f"Обновлено заявок («Закрыта»): {updated}")

    @admin.action(description="Перевести в статус: Спам")
    def mark_as_spam(self, request, queryset):
        updated = queryset.update(status="spam")
        self.message_user(request, f"Обновлено заявок («Спам»): {updated}")

@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):
    list_display = ("portal_label", "notify_in_telegram", "notify_by_email", "notify_in_whatsapp", "whatsapp_recipient_phone", "updated_at")
    fieldsets = (
        ("Общее", {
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