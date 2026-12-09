from django.shortcuts import get_object_or_404, render
from .models import (
    CompanyAdvantage,
    PartnerLogo,
    PortfolioProject,
    ProcessStep,
    Review,
    SiteSettings,
    StoneCategory,
    StoneProduct,
)


def home(request):
    site_settings = SiteSettings.objects.first()
    featured_categories = StoneCategory.objects.filter(
        is_active=True, is_featured=True
    ).order_by("sort_order", "name")
    company_advantages = CompanyAdvantage.objects.filter(is_active=True).order_by("sort_order", "id")
    process_steps = ProcessStep.objects.filter(is_active=True).order_by("sort_order", "id")
    partner_logos = PartnerLogo.objects.filter(is_active=True).order_by("sort_order", "name")
    portfolio_projects = PortfolioProject.objects.filter(is_featured=True).order_by("sort_order", "-created_at")
    featured_reviews = Review.objects.filter(is_published=True, is_featured=True).order_by("-created_at")

    return render(
        request,
        "catalog/home.html",
        {
            "site_settings": site_settings,
            "featured_categories": featured_categories,
            "company_advantages": company_advantages,
            "process_steps": process_steps,
            "partner_logos": partner_logos,
            "portfolio_projects": portfolio_projects,
            "featured_reviews": featured_reviews,
        },
    )


def category_detail(request, slug: str):
    category = get_object_or_404(StoneCategory, slug=slug, is_active=True)
    products = StoneProduct.objects.filter(
        category=category, is_published=True
    ).prefetch_related("images").order_by("sort_order", "-created_at")
    return render(
        request,
        "catalog/category_detail.html",
        {
            "category": category,
            "products": products,
        },
    )


def product_detail(request, slug: str):
    product = get_object_or_404(
        StoneProduct.objects.select_related("category").prefetch_related("images"),
        slug=slug,
        is_published=True,
    )
    return render(
        request,
        "catalog/product_detail.html",
        {
            "product": product,
        },
    )