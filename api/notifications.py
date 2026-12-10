import html
import json
import logging
import os
import re
import urllib.error
import urllib.request
from typing import Optional

from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone

from catalog.models import NotificationSettings

logger = logging.getLogger("stoneportal.notifications")


def _clean_phone_digits(phone: str) -> str:
    return re.sub(r"\D", "", phone or "")


def build_lead_message(
    *,
    portal_label: str,
    name: str,
    phone: str,
    request_type_label: str,
    product_title: Optional[str] = None,
    email: str = "",
    comment: str = "",
    source_url: str = "",
) -> dict[str, str]:
    now_local = timezone.localtime(timezone.now())
    dt_str = now_local.strftime("%d.%m.%Y %H:%M")

    display_name = (name or "").strip() or "Не указано"
    display_phone = (phone or "").strip() or "—"
    display_email = (email or "").strip() or "Не указан"
    topic_parts = [request_type_label]
    if product_title:
        topic_parts.append(product_title)
    if source_url:
        topic_parts.append(source_url)
    display_topic = " · ".join(topic_parts)
    display_comment = (comment or "").strip() or "Заявка на обратный звонок / расчёт"

    plain_text = (
        f"🚨 НОВАЯ ЗАЯВКА С САЙТА\n"
        f"{portal_label}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 Дата: {dt_str}\n"
        f"👤 Имя: {display_name}\n"
        f"📞 Телефон: {display_phone}\n"
        f"✉️ Email: {display_email}\n"
        f"📌 Тема: {display_topic}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💬 Сообщение:\n"
        f"{display_comment}"
    )

    html_text = (
        f"🚨 <b>НОВАЯ ЗАЯВКА С САЙТА</b>\n"
        f"<i>{html.escape(portal_label)}</i>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <b>Дата:</b> {html.escape(dt_str)}\n"
        f"👤 <b>Имя:</b> {html.escape(display_name)}\n"
        f"📞 <b>Телефон:</b> {html.escape(display_phone)}\n"
        f"✉️ <b>Email:</b> {html.escape(display_email)}\n"
        f"📌 <b>Тема:</b> {html.escape(display_topic)}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💬 <b>Сообщение:</b>\n"
        f"<blockquote>{html.escape(display_comment)}</blockquote>"
    )

    html_email_body = (
        f"<div style=\"font-family:Segoe UI,Arial,sans-serif;max-width:600px;background:#141210;color:#f5f5f4;"
        f"border:1px solid #292524;border-radius:12px;padding:24px;\">"
        f"<div style=\"font-size:16px;font-weight:700;letter-spacing:0.04em;color:#fbbf24;\">"
        f"🚨 НОВАЯ ЗАЯВКА С САЙТА</div>"
        f"<div style=\"font-size:13px;font-style:italic;color:#a8a29e;margin-top:4px;\">{html.escape(portal_label)}</div>"
        f"<hr style=\"border:none;border-top:1px solid #292524;margin:16px 0;\">"
        f"<p style=\"margin:6px 0;font-size:14px;\">🕒 <b>Дата:</b> {html.escape(dt_str)}</p>"
        f"<p style=\"margin:6px 0;font-size:14px;\">👤 <b>Имя:</b> {html.escape(display_name)}</p>"
        f"<p style=\"margin:6px 0;font-size:14px;\">📞 <b>Телефон:</b> {html.escape(display_phone)}</p>"
        f"<p style=\"margin:6px 0;font-size:14px;\">✉️ <b>Email:</b> {html.escape(display_email)}</p>"
        f"<p style=\"margin:6px 0;font-size:14px;\">📌 <b>Тема:</b> {html.escape(display_topic)}</p>"
        f"<hr style=\"border:none;border-top:1px solid #292524;margin:16px 0;\">"
        f"<p style=\"margin:0 0 8px;font-size:14px;\">💬 <b>Сообщение:</b></p>"
        f"<div style=\"background:#1c1917;border-left:3px solid #f59e0b;padding:12px 14px;border-radius:6px;"
        f"font-size:14px;color:#e7e5e4;white-space:pre-line;\">{html.escape(display_comment)}</div>"
        f"</div>"
    )

    return {
        "plain": plain_text,
        "html": html_text,
        "email_html": html_email_body,
    }


def _post_json(url: str, payload: dict, token: str = "") -> None:
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        resp.read()


def send_telegram_notification(cfg: NotificationSettings, html_message: str) -> None:
    token = (cfg.telegram_bot_token or os.environ.get("TELEGRAM_BOT_TOKEN", "")).strip()
    chat_id = (cfg.telegram_chat_id or os.environ.get("TELEGRAM_CHAT_ID", "")).strip()
    if not token or not chat_id:
        logger.warning("Telegram notification skipped: token or chat_id is empty")
        return

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    _post_json(
        url,
        {
            "chat_id": chat_id,
            "text": html_message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
    )


def send_email_notification(cfg: NotificationSettings, subject: str, plain_text: str, html_body: str) -> None:
    raw_recipients = cfg.email_recipients or os.environ.get("NOTIFICATION_EMAIL_TO", "")
    recipients = [r.strip() for r in raw_recipients.split(",") if r.strip()]
    if not recipients:
        logger.warning("Email notification skipped: no recipients configured")
        return

    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None) or os.environ.get(
        "DEFAULT_FROM_EMAIL", "noreply@stoneportal.local"
    )
    msg = EmailMessage(
        subject=subject,
        body=plain_text,
        from_email=from_email,
        to=recipients,
    )
    msg.content_subtype = "plain"
    # Добавляем HTML-альтернативу через attach_alternative
    from django.core.mail import EmailMultiAlternatives

    alt_msg = EmailMultiAlternatives(
        subject=subject,
        body=plain_text,
        from_email=from_email,
        to=recipients,
    )
    alt_msg.attach_alternative(html_body, "text/html")
    alt_msg.send(fail_silently=False)


def send_whatsapp_notification(cfg: NotificationSettings, plain_text: str) -> None:
    recipient_digits = _clean_phone_digits(cfg.whatsapp_recipient_phone)
    api_url = (cfg.whatsapp_api_url or os.environ.get("WHATSAPP_API_URL", "")).strip()
    token = (cfg.whatsapp_api_token or os.environ.get("WHATSAPP_API_TOKEN", "")).strip()

    if not recipient_digits or not api_url:
        logger.warning("WhatsApp notification skipped: recipient phone or api_url is missing")
        return

    # Если используется WhatsApp Cloud API (messages endpoint), отправляем стандартный payload;
    # для кастомного HTTP-шлюза передаём phone + message.
    if api_url.rstrip("/").endswith("/messages"):
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient_digits,
            "type": "text",
            "text": {"preview_url": False, "body": plain_text},
        }
    else:
        payload = {
            "to": recipient_digits,
            "phone": recipient_digits,
            "phone_number_id": (cfg.whatsapp_phone_number_id or "").strip(),
            "message": plain_text,
            "text": plain_text,
        }

    _post_json(api_url, payload, token=token)


def dispatch_lead_notifications(
    *,
    name: str,
    phone: str,
    request_type_label: str,
    product_title: Optional[str] = None,
    email: str = "",
    comment: str = "",
    source_url: str = "",
) -> None:
    cfg = NotificationSettings.objects.order_by("-id").first()
    if not cfg:
        return

    portal_label = (cfg.portal_label or "StonePortal").strip()
    built = build_lead_message(
        portal_label=portal_label,
        name=name,
        phone=phone,
        request_type_label=request_type_label,
        product_title=product_title,
        email=email,
        comment=comment,
        source_url=source_url,
    )

    if cfg.notify_in_telegram:
        try:
            send_telegram_notification(cfg, built["html"])
        except (urllib.error.URLError, TimeoutError, Exception) as exc:
            logger.exception("Failed to send Telegram notification: %s", exc)

    if cfg.notify_by_email:
        try:
            prefix = (cfg.email_subject_prefix or "Новая заявка с сайта").strip()
            phone_short = (phone or "").strip()
            subject = f"{prefix} — {phone_short}" if phone_short else prefix
            send_email_notification(cfg, subject, built["plain"], built["email_html"])
        except Exception as exc:
            logger.exception("Failed to send Email notification: %s", exc)

    if cfg.notify_in_whatsapp:
        try:
            send_whatsapp_notification(cfg, built["plain"])
        except (urllib.error.URLError, TimeoutError, Exception) as exc:
            logger.exception("Failed to send WhatsApp notification: %s", exc)