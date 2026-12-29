import json
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings

from .models import Brand, Client, Document, Item, Lead, Product


class SiteTests(TestCase):
    def test_pages_open(self):
        for url in ['/', '/catalog/', '/request/', '/request/?item=nasosy', '/request/?item=net-takogo', '/sent/', '/brands/', '/clients/', '/docs/', '/about/']:
            self.assertEqual(self.client.get(url).status_code, 200, url)
        self.assertEqual(Product.objects.count(), 22)
        self.assertContains(self.client.get('/request/?item=nasosy'), 'value="nasosy" data-kind="pump" selected')

    def test_question_saved(self):
        r = self.client.post('/', {'name': 'Тест', 'contact': '123', 'comment': 'Вопрос'})
        self.assertRedirects(r, '/sent/')
        self.assertEqual(Lead.objects.get().comment, 'Вопрос')

    def test_invalid_question_keeps_input(self):
        r = self.client.post('/', {'name': 'Тест', 'contact': '', 'comment': 'Вопрос'})
        self.assertContains(r, 'class="err"')
        self.assertContains(r, 'value="Тест"')
        self.assertFalse(Lead.objects.exists())

    def test_quote_saved_with_known_params_only(self):
        self.client.post('/request/', {
            'type': 'nasosy', 'name': 'Тест', 'contact': 'a@b.kz',
            'param:Напор, м': '20', 'param:Чужое поле': 'x'})
        lead = Lead.objects.get()
        self.assertEqual((lead.subject, lead.params), ('Насосы', 'Напор, м: 20'))

    def test_spam_ignored(self):
        self.client.post('/', {'name': 'Бот', 'contact': '1', 'comment': 'x', 'website': 'spam'})
        self.assertFalse(Lead.objects.exists())

    def test_admin(self):
        self.client.force_login(get_user_model().objects.create_superuser('test'))
        Lead.objects.create(subject='x', name='y', contact='z')
        for m in ['category', 'product', 'item', 'brand', 'client', 'document', 'contacts', 'lead']:
            self.assertEqual(self.client.get(f'/admin/shop/{m}/').status_code, 200, m)
        self.assertEqual(self.client.get(f'/admin/shop/lead/{Lead.objects.get().pk}/change/').status_code, 200)
        self.assertTrue(Brand.objects.exists())

    def test_showcase(self):
        self.assertEqual(Item.objects.count(), 22)
        self.assertEqual(self.client.get('/').content.count(b'class="card item"'), 8)
        self.assertEqual(self.client.get('/catalog/').content.count(b'class="card item"'), 22)
        for item in Item.objects.all():
            self.assertTrue(item.image.storage.exists(item.image.name), item.image.name)
            self.assertContains(self.client.get(item.get_absolute_url()), item.spec_rows[0][1])
        for url in ['/', '/catalog/', '/catalog/nasosy-1/']:
            self.assertNotContains(self.client.get(url), '₸')
            self.assertNotContains(self.client.get(url), 'В наличии')
        self.assertEqual(self.client.get('/catalog/net-takogo/').status_code, 404)

    def test_quote_prefilled_from_item(self):
        self.assertContains(self.client.get('/request/', {'item': 'nasosy', 'model': 'Насос "А"'}), 'value="Насос &quot;А&quot;"')

    def test_item_without_photo_and_specs(self):
        item = Item.objects.first()
        item.image, item.specs = '', ''
        item.save()
        for url in ['/catalog/', item.get_absolute_url()]:
            self.assertContains(self.client.get(url), 'Связаться для заказа')

    def test_search(self):
        def names(q):
            return [i['name'] for i in self.client.get('/search/', {'q': q}).json()['items']]
        for q in ['насос', 'НАСОСЫ', 'центробежный насос']:
            self.assertEqual(names(q)[0], 'Насос центробежный 5,5 кВт', q)
        self.assertTrue(names('емкость'))
        self.assertEqual(names('абракадабра'), [])
        self.assertEqual(names(''), [])
        self.assertContains(self.client.get('/catalog/', {'q': '"><b>'}), 'value="&quot;&gt;&lt;b&gt;"')

    def test_map_on_home(self):
        self.assertContains(self.client.get('/'), 'marker=43.2383,76.9455')

    def test_company_pages(self):
        self.assertContains(self.client.get('/brands/'), 'Alfa Laval')
        about = self.client.get('/about/')
        self.assertContains(about, 'Для производства важны две вещи')
        home = self.client.get('/')
        self.assertContains(home, 'id="contacts"')
        # О компании ничего не выдумываем: ни года основания, ни «лет на рынке»
        for page in (home, about):
            for word in ('2016', 'лет на рынке', 'партнёр'):
                self.assertNotContains(page, word)
        # Пока в базе нет клиентов и документов, их не видно ни в меню, ни на главной
        self.assertNotContains(home, 'href="/clients/"')
        self.assertNotContains(home, 'href="/docs/"')
        self.assertNotContains(home, 'id="clients"')
        Client.objects.create(name='ТОО «Тест»', industry='food', featured=True)
        Document.objects.create(title='Свидетельство', kind='reg')
        home = self.client.get('/')
        self.assertContains(home, 'href="/clients/"')
        self.assertContains(home, 'href="/docs/"')
        self.assertContains(home, 'logo-tile client')
        self.assertContains(self.client.get('/docs/'), 'Запросить копию')
        self.assertNotContains(self.client.get('/request/'), 'id="contacts"')


LEAD_CHANNELS = dict(LEADS_ASYNC=False, EMAIL_HOST_USER='site@gmail.com', EMAIL_HOST_PASSWORD='x',
                     LEADS_EMAIL=['sales@gmail.com'], LEADS_SHEET_URL='https://script.google.com/x/exec',
                     LEADS_SHEET_TOKEN='secret', SITE_URL='https://technivex.kz')


@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', **LEAD_CHANNELS)
class LeadDeliveryTests(TestCase):
    def post(self, url, data, answer=b'{"ok":true}'):
        with mock.patch('shop.notify.urllib.request.urlopen') as urlopen, \
                self.captureOnCommitCallbacks(execute=True):
            urlopen.return_value.__enter__.return_value.read.return_value = answer
            r = self.client.post(url, data)
        return r, urlopen

    def test_quote_goes_to_mail_and_sheet(self):
        r, urlopen = self.post('/request/', {'type': 'nasosy', 'name': 'Асан', 'company': 'ТОО Нур',
                                             'contact': 'asan@nur.kz', 'param:Напор, м': '20', 'comment': 'Срочно'})
        self.assertRedirects(r, '/sent/')
        lead = Lead.objects.get()
        msg = mail.outbox[0]
        self.assertEqual(msg.subject, f'Заявка №{lead.pk}: Насосы, Асан, ТОО Нур')
        self.assertEqual((msg.to, msg.reply_to), (['sales@gmail.com'], ['asan@nur.kz']))
        for text in ('Откуда: Опросный лист', 'Имя: Асан', 'Сообщение: Срочно', 'Параметры:\nНапор, м: 20',
                     f'https://technivex.kz/admin/shop/lead/{lead.pk}/change/'):
            self.assertIn(text, msg.body)
        sent = json.loads(urlopen.call_args.args[0].data)
        self.assertEqual(sent['token'], 'secret')
        self.assertEqual((sent['row']['Тема'], sent['row']['Компания'], sent['row']['Номер заявки']),
                         ('Насосы', 'ТОО Нур', lead.pk))

    def test_question_marked_as_question(self):
        _, urlopen = self.post('/', {'name': 'Ерлан', 'contact': '+7 700 000 00 00', 'comment': 'Есть ли в наличии?'})
        msg = mail.outbox[0]
        self.assertIn('Откуда: Вопрос (форма «Напишите нам»)', msg.body)
        self.assertEqual(msg.reply_to, [])  # телефон — не адрес для ответа
        self.assertEqual(json.loads(urlopen.call_args.args[0].data)['row']['Сообщение'], 'Есть ли в наличии?')

    def test_channel_failure_keeps_lead(self):
        with self.assertLogs('shop.notify', 'ERROR') as logs:
            r, _ = self.post('/', {'name': 'Тест', 'contact': '1', 'comment': 'x'}, answer=b'{"ok":false}')
        self.assertRedirects(r, '/sent/')
        self.assertTrue(Lead.objects.exists())
        self.assertEqual(len(mail.outbox), 1)  # почта ушла, хотя таблица отказала
        self.assertIn('таблица', logs.output[0])

    @override_settings(EMAIL_HOST_PASSWORD='', LEADS_SHEET_URL='')
    def test_not_configured_sends_nothing(self):
        _, urlopen = self.post('/', {'name': 'Тест', 'contact': '1', 'comment': 'x'})
        self.assertEqual((len(mail.outbox), urlopen.called), (0, False))

    def test_edit_in_admin_does_not_resend(self):
        self.post('/', {'name': 'Тест', 'contact': '1', 'comment': 'x'})
        with self.captureOnCommitCallbacks(execute=True):
            Lead.objects.get().save()
        self.assertEqual(len(mail.outbox), 1)
