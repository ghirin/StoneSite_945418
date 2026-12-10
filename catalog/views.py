from django.db.models import Q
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
    ).prefetch_related("images")

    search_query = request.GET.get("q", "").strip()
    application = request.GET.get("application", "").strip()
    in_stock_param = request.GET.get("in_stock", "").strip()
    sort_by = request.GET.get("sort", "").strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(sku__icontains=search_query)
            | Q(origin_region__icontains=search_query)
            | Q(color_tone__icontains=search_query)
            | Q(summary__icontains=search_query)
        )

    valid_apps = {choice[0] for choice in StoneProduct.ApplicationChoices.choices}
    if application in valid_apps:
        products = products.filter(application=application)
    else:
        application = ""

    only_in_stock = in_stock_param in {"1", "true", "on"}
    if only_in_stock:
        products = products.filter(in_stock=True)

    sort_map = {
        "price_asc": ("price", "sort_order", "name"),
        "price_desc": ("-price", "sort_order", "name"),
        "name_asc": ("name", "sort_order"),
    }
    products = products.order_by(*sort_map.get(sort_by, ("sort_order", "-created_at")))

    return render(
        request,
        "catalog/category_detail.html",
        {
            "category": category,
            "products": products,
            "search_query": search_query,
            "current_application": application,
            "only_in_stock": only_in_stock,
            "current_sort": sort_by,
            "application_choices": StoneProduct.ApplicationChoices.choices,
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