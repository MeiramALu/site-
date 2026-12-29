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
    """Марка, оборудование которой подбираем: на сайте раздел «Марки»."""
    name = models.CharField('название', max_length=80, unique=True)
    country = models.CharField('страна', max_length=60, blank=True)
    description = models.CharField('основная продукция', max_length=200, blank=True)
    logo = models.ImageField('логотип', upload_to='brands/', blank=True, help_text='Без логотипа на сайте будет название.')
    website = models.URLField('сайт', blank=True)
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'марка'
        verbose_name_plural = 'марки'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name


class Client(models.Model):
    name = models.CharField('название', max_length=120)
    industry = models.CharField('отрасль', max_length=60, choices=[
        ('food', 'Пищевая промышленность'), ('pharma', 'Фармацевтика'), ('energy', 'Энергетика'),
        ('oil', 'Нефть и газ'), ('mining', 'Горная добыча и металлургия'), ('chem', 'Химия'), ('utility', 'Водоканалы и ЖКХ')])
    city = models.CharField('город', max_length=60, blank=True)
    logo = models.ImageField('логотип', upload_to='clients/', blank=True, help_text='Без логотипа на сайте будет название.')
    supplied = models.CharField('что поставили', max_length=200, blank=True)
    featured = models.BooleanField('показывать на главной', default=True)
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'клиент'
        verbose_name_plural = 'клиенты'
        ordering = ['order', 'id']

    def __str__(self):
        return self.name

    @property
    def initials(self):
        words = [w for w in self.name.replace('«', ' ').replace('»', ' ').split() if w not in ('ТОО', 'АО', 'ИП')]
        return ''.join(w[0] for w in words[:2]).upper()


class Document(models.Model):
    KINDS = [('cert', 'Сертификаты'), ('dealer', 'Дилерские письма'), ('reg', 'Регистрационные документы'), ('other', 'Прочее')]
    title = models.CharField('название', max_length=200)
    kind = models.CharField('раздел', max_length=10, choices=KINDS)
    issuer = models.CharField('кем выдан', max_length=150, blank=True)
    year = models.PositiveSmallIntegerField('год', null=True, blank=True)
    file = models.FileField('файл (PDF или картинка)', upload_to='docs/', blank=True, help_text='Без файла посетитель сможет запросить копию.')
    order = models.PositiveSmallIntegerField('порядок', default=0)

    class Meta:
        verbose_name = 'документ'
        verbose_name_plural = 'документы'
        ordering = ['kind', 'order', 'id']

    def __str__(self):
        return self.title


class Contacts(models.Model):
    """Единственная запись: контакты, которые видны на всех страницах."""
    phone = models.CharField('телефон', max_length=40)
    phone2 = models.CharField('второй телефон', max_length=40, blank=True)
    email = models.EmailField('почта')
    hours = models.CharField('часы работы', max_length=80, blank=True)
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

    @property
    def phone2_link(self):
        return ''.join(c for c in self.phone2 if c.isdigit() or c == '+')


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
