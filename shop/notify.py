"""Дублирование новой заявки на почту Gmail и в Google Таблицу.

Заявка уже сохранена в базе (админка), поэтому сбой почты или таблицы не теряет её:
ошибка пишется в лог, посетитель видит обычное «Спасибо».
"""
import json
import logging
import threading
import urllib.request

from django.conf import settings
from django.core.mail import EmailMessage
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.urls import reverse
from django.utils import timezone

from .models import Lead

log = logging.getLogger(__name__)
QUESTION = 'Вопрос с сайта'


def describe(lead):
    """Поля заявки в одном порядке для письма и таблицы: кто, по какому вопросу, что нужно, зачем."""
    is_question = lead.subject == QUESTION
    return {
        'Дата': timezone.localtime(lead.created).strftime('%d.%m.%Y %H:%M'),
        'Откуда': 'Вопрос (форма «Напишите нам»)' if is_question else 'Опросный лист',
        'Тема': '' if is_question else lead.subject,
        'Имя': lead.name,
        'Компания': lead.company,
        'Телефон или почта': lead.contact,
        'Марка или модель': lead.model,
        'Количество': lead.qty,
        'Параметры': lead.params,
        'Сообщение': lead.comment,
        'Номер заявки': lead.pk,
        'Ссылка в админке': settings.SITE_URL + reverse('admin:shop_lead_change', args=[lead.pk]),
    }


def send_email(lead, data):
    if not (settings.EMAIL_HOST_USER and settings.EMAIL_HOST_PASSWORD and settings.LEADS_EMAIL):
        return
    who = ', '.join(v for v in (data['Имя'], data['Компания']) if v)
    topic = data['Тема'] or data['Откуда']
    body = '\n'.join(f'{k}: {v}' for k, v in data.items() if v not in ('', None) and k != 'Параметры')
    if data['Параметры']:
        body += '\n\nПараметры:\n' + data['Параметры']
    msg = EmailMessage(f'Заявка №{lead.pk}: {topic}, {who}', body, to=settings.LEADS_EMAIL,
                       reply_to=[lead.contact] if '@' in lead.contact else None)
    msg.send()


def send_sheet(lead, data):
    if not settings.LEADS_SHEET_URL:
        return
    payload = json.dumps({'token': settings.LEADS_SHEET_TOKEN, 'row': data}, ensure_ascii=False).encode()
    req = urllib.request.Request(settings.LEADS_SHEET_URL, payload, {'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=20) as r:
        answer = r.read().decode(errors='replace')
    if '"ok":true' not in answer.replace(' ', ''):
        raise RuntimeError(f'таблица ответила: {answer[:200]}')


def deliver(lead):
    data = describe(lead)
    for name, send in (('почта', send_email), ('таблица', send_sheet)):
        try:
            send(lead, data)
        except Exception:
            log.exception('Заявка %s не ушла в канал «%s» (в админке она есть)', lead.pk, name)


@receiver(post_save, sender=Lead)
def on_new_lead(sender, instance, created, **kwargs):
    if not created:
        return
    if settings.LEADS_ASYNC:
        run = lambda: threading.Thread(target=deliver, args=(instance,), daemon=True).start()
    else:
        run = lambda: deliver(instance)
    transaction.on_commit(run)
