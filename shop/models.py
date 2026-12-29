from django.db import models
from django.urls import reverse

from .params import KIND_CHOICES


class Category(models.Model):
    name = models.CharField('название', max_length=120)
    slug = models.SlugField('адрес (латиницей)', unique=True)
    icon = models.TextField('SVG-код значка', blank=True, help_text='Содержимое <svg> размером 92×76. Можно оставить пустым.')
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'раздел каталога'
        verbose_name_plural = 'разделы каталога'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Product(models.Model):
    category = models.ForeignKey(Category, models.CASCADE, related_name='products', verbose_name='раздел')
    name = models.CharField('название', max_length=120)
    slug = models.SlugField('адрес (латиницей)', unique=True)
    description = models.TextField('описание', blank=True)
    kind = models.CharField('поля опросного листа', max_length=10, choices=KIND_CHOICES)
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'вид оборудования'
        verbose_name_plural = 'виды оборудования'
        ordering = ['category__order', 'order', 'id']

    def __str__(self):
        return self.name


class Item(models.Model):
    """Товар на витрине."""
    product = models.ForeignKey(Product, models.CASCADE, related_name='items', verbose_name='вид оборудования')
    name = models.CharField('название', max_length=150)
    slug = models.SlugField('адрес (латиницей)', max_length=80, unique=True)
    image = models.ImageField('фото', upload_to='items/', blank=True, help_text='Лучше всего 1000×750 на светлом фоне.')
    summary = models.CharField('коротко', max_length=200, help_text='Одна строка для карточки.')
    description = models.TextField('описание', blank=True)
    specs = models.TextField('характеристики', blank=True, help_text='Каждая с новой строки, например: Мощность: 5,5 кВт')
    featured = models.BooleanField('показывать на главной', default=False)
    is_demo = models.BooleanField('пример', default=False, help_text='На сайте появится пометка, что данные указаны для примера.')
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'товар'
        verbose_name_plural = 'товары'
        ordering = ['product__category__order', 'product__order', 'order', 'id']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('item', args=[self.slug])

    @property
    def spec_rows(self):
        rows = (line.partition(':') for line in self.specs.splitlines() if line.strip())
        return [(name.strip(), value.strip()) for name, _, value in rows]


class Brand(models.Model):
    name = models.CharField('название', max_length=80, unique=True)
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'марка'
        verbose_name_plural = 'марки'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Contacts(models.Model):
    """Единственная запись: контакты, которые видны на всех страницах."""
    phone = models.CharField('телефон', max_length=40)
    email = models.EmailField('почта')
    address = models.CharField('адрес', max_length=200)
    lat = models.FloatField('широта', default=43.2383, help_text='Точка на карте. Координаты можно скопировать из Google Карт или 2ГИС.')
    lon = models.FloatField('долгота', default=76.9455)

    class Meta:
        verbose_name = verbose_name_plural = 'контакты'

    def __str__(self):
        return 'Контакты на сайте'

    @property
    def map_embed(self):
        box = f'{self.lon - .008:.5f},{self.lat - .004:.5f},{self.lon + .008:.5f},{self.lat + .004:.5f}'
        return f'https://www.openstreetmap.org/export/embed.html?bbox={box}&layer=mapnik&marker={self.lat},{self.lon}'

    @property
    def map_2gis(self):
        return f'https://2gis.kz/almaty?m={self.lon}%2C{self.lat}%2F17'

    @property
    def map_route(self):
        return f'https://www.google.com/maps/dir/?api=1&destination={self.lat},{self.lon}'

    @property
    def phone_link(self):
        return ''.join(c for c in self.phone if c.isdigit() or c == '+')


class Lead(models.Model):
    created = models.DateTimeField('получена', auto_now_add=True)
    done = models.BooleanField('обработана', default=False)
    subject = models.CharField('тема', max_length=150)
    name = models.CharField('имя', max_length=100)
    contact = models.CharField('телефон или почта', max_length=150)
    company = models.CharField('компания', max_length=150, blank=True)
    model = models.CharField('марка или модель', max_length=150, blank=True)
    qty = models.CharField('количество', max_length=50, blank=True)
    params = models.TextField('параметры', blank=True)
    comment = models.TextField('сообщение', max_length=5000, blank=True)

    class Meta:
        verbose_name = 'заявка'
        verbose_name_plural = 'заявки'
        ordering = ['-created']

    def __str__(self):
        return f'{self.subject}, {self.name}'
