from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Brand, Item, Lead, Product


class SiteTests(TestCase):
    def test_pages_open(self):
        for url in ['/', '/catalog/', '/request/', '/request/?item=nasosy', '/request/?item=net-takogo', '/sent/']:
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
        for m in ['category', 'product', 'item', 'brand', 'contacts', 'lead']:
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
