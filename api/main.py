import os
import re
from typing import Optional

import django
from asgiref.sync import sync_to_async
from fastapi import BackgroundTasks, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from api.notifications import dispatch_lead_notifications
from catalog.models import (  # noqa: E402
    CallbackRequest,
    PartnerLogo,
    PortfolioProject,
    Review,
    StoneCategory,
    StoneProduct,
)


def _get_cors_origins() -> list[str]:
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    raw = os.environ.get("CORS_ORIGINS", "http://127.0.0.1:8000,http://localhost:8000").strip()
    if raw == "*":
        return ["*"]
    origins = [o.strip() for o in raw.split(",") if o.strip()]
    return origins or ["http://127.0.0.1:8000", "http://localhost:8000"]

app = FastAPI(title="StonePortal API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class CallbackLeadIn(BaseModel):
    name: str = Field(default="", max_length=120)
    phone: str = Field(..., min_length=7, max_length=32)
    agreed: bool = Field(default=True)
    request_type: str = Field(default="callback", max_length=20)
    comment: str = Field(default="", max_length=2000)
    product_slug: Optional[str] = Field(default=None, max_length=200)
    source_url: str = Field(default="", max_length=300)


def _normalize_phone(raw_phone: str) -> str:
    cleaned = re.sub(r"[^\d+]", "", raw_phone.strip())
    if cleaned and not cleaned.startswith("+"):
        cleaned = "+" + cleaned
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) < 7 or len(digits) > 15:
        raise ValueError("Invalid phone number length")
    return cleaned


@app.get("/api/v1/health")
async def health() -> dict:
    return {"status": "ok", "service": "stoneportal-api"}


@app.get("/api/v1/categories/featured/")
async def list_featured_categories() -> list[dict]:
    @sync_to_async
    def _query():
        qs = StoneCategory.objects.filter(is_active=True, is_featured=True).order_by("sort_order", "name")
        return [
            {
                "id": c.id,
                "name": c.name,
                "slug": c.slug,
                "short_description": c.short_description,
            }
            for c in qs
        ]

    return await _query()


@app.get("/api/v1/products/")
async def list_products(
    category: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
    application: Optional[str] = Query(default=None),
    in_stock: Optional[bool] = Query(default=None),
    sort: Optional[str] = Query(default=None),
) -> list[dict]:
    @sync_to_async
    def _query():
        from django.db.models import Q

        qs = StoneProduct.objects.filter(is_published=True).select_related("category")
        if category:
            qs = qs.filter(category__slug=category)
        if q and q.strip():
            term = q.strip()
            qs = qs.filter(
                Q(name__icontains=term)
                | Q(sku__icontains=term)
                | Q(origin_region__icontains=term)
                | Q(color_tone__icontains=term)
                | Q(summary__icontains=term)
            )
        if application and application.strip():
            qs = qs.filter(application=application.strip())
        if in_stock is not None:
            qs = qs.filter(in_stock=in_stock)

        sort_map = {
            "price_asc": ("price", "sort_order", "name"),
            "price_desc": ("-price", "sort_order", "name"),
            "name_asc": ("name", "sort_order"),
        }
        qs = qs.order_by(*sort_map.get(sort or "", ("sort_order", "-created_at")))

        return [
            {
                "id": p.id,
                "sku": p.sku,
                "name": p.name,
                "slug": p.slug,
                "category": p.category.slug,
                "application": p.application,
                "price": str(p.price) if p.price is not None else None,
                "unit": p.unit,
                "in_stock": p.in_stock,
            }
            for p in qs
        ]

    return await _query()


@app.get("/api/v1/portfolio/")
async def list_portfolio(featured: Optional[bool] = Query(default=None)) -> list[dict]:
    @sync_to_async
    def _query():
        qs = PortfolioProject.objects.all()
        if featured is not None:
            qs = qs.filter(is_featured=featured)
        return [
            {
                "id": item.id,
                "title": item.title,
                "slug": item.slug,
                "stone_summary": item.stone_summary,
                "location": item.location,
                "image": item.image.url if item.image else None,
            }
            for item in qs.order_by("sort_order", "-created_at")
        ]

    return await _query()


@app.get("/api/v1/reviews/")
async def list_reviews(featured: Optional[bool] = Query(default=None)) -> list[dict]:
    @sync_to_async
    def _query():
        qs = Review.objects.filter(is_published=True)
        if featured is not None:
            qs = qs.filter(is_featured=featured)
        return [
            {
                "id": r.id,
                "author_name": r.author_name,
                "role_or_city": r.role_or_city,
                "text": r.text,
                "rating": r.rating,
            }
            for r in qs.order_by("-created_at")
        ]

    return await _query()


@app.get("/api/v1/partners/")
async def list_partners() -> list[dict]:
    @sync_to_async
    def _query():
        qs = PartnerLogo.objects.filter(is_active=True).order_by("sort_order", "name")
        return [
            {
                "id": partner.id,
                "name": partner.name,
                "website": partner.website,
                "logo": partner.logo.url if partner.logo else None,
            }
            for partner in qs
        ]

    return await _query()


@app.post("/api/v1/leads/callback", status_code=201)
async def create_callback_lead(payload: CallbackLeadIn, background_tasks: BackgroundTasks) -> dict:
    if not payload.agreed:
        raise HTTPException(status_code=400, detail="Agreement is required")
    try:
        normalized_phone = _normalize_phone(payload.phone)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    @sync_to_async
    def _save():
        product_obj = None
        if payload.product_slug:
            product_obj = StoneProduct.objects.filter(slug=payload.product_slug).first()

        valid_types = {choice[0] for choice in CallbackRequest.RequestType.choices}
        req_type = payload.request_type if payload.request_type in valid_types else CallbackRequest.RequestType.CALLBACK

        lead = CallbackRequest.objects.create(
            product=product_obj,
            request_type=req_type,
            name=payload.name.strip(),
            phone=normalized_phone,
            agreed=payload.agreed,
            comment=payload.comment.strip(),
            source_url=payload.source_url.strip(),
        )
        type_label = lead.get_request_type_display()
        product_title = product_obj.name if product_obj else None
        return lead.id, type_label, product_title

    lead_id, type_label, product_title = await _save()

    background_tasks.add_task(
        dispatch_lead_notifications,
        name=payload.name.strip(),
        phone=normalized_phone,
        request_type_label=type_label,
        product_title=product_title,
        comment=payload.comment.strip(),
        source_url=payload.source_url.strip(),
    )

    return {"ok": True, "id": lead_id, "message": "Заявка успешно отправлена!"}