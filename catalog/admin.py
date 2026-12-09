from django.contrib import admin
from .models import (
    CallbackRequest,
    CompanyAdvantage,
    PartnerLogo,
    PortfolioProject,
    ProcessStep,
    ProductImage,
    Review,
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
    list_display = ("id", "name", "phone", "request_type", "status", "product", "created_at")
    list_filter = ("request_type", "status", "created_at")
    list_editable = ("status",)
    search_fields = ("name", "phone", "comment")