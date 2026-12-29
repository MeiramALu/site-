from django.core.management.base import BaseCommand

from shop.models import Lead

LEADS = [
    ('Насосы', 'Айгерим Сапарова', '+7 701 111 22 33', 'ТОО «Алатау Сүт»', 'Alfa Laval LKH-20', '2 шт.', 'Расход 25 м³/ч, напор 32 м, CIP-мойка', 'Нужна замена двух насосов на линии пастеризации.', True),
    ('Расходомеры', 'Ержан Бекмуханов', 'energo@example.kz', 'АО «Жетысу Энерго Сервис»', 'Endress+Hauser Promag W 400', '4 шт.', 'DN100, вода, 0–150 м³/ч', '', False),
    ('Консультация', 'Дмитрий Ким', '+7 777 555 44 11', 'ТОО «Дала Фарм»', '', '', '', 'Подберите датчики давления для чистых помещений, нужен сертификат.', False),
    ('Теплообменники', 'Асель Нурланова', 'tech@example.kz', 'ТОО «Каспий Ойл Сервис»', 'пластинчатый, 400 кВт', '1 шт.', 'Масло/вода, 90→60 °C', '', True),
    ('Запасные части', 'Марат Ахметов', '+7 705 909 10 10', 'ТОО «Сарыарка Тау-Кен»', 'Siemens SINAMICS G120', '3 шт.', '', 'Нужны частотники и модули управления, срок до конца месяца.', False),
]


class Command(BaseCommand):
    help = 'Добавляет примерные заявки (если заявок ещё нет).'

    def handle(self, *args, **options):
        if Lead.objects.exists():
            self.stdout.write('Заявки уже есть, ничего не добавлено.')
            return
        keys = ('subject', 'name', 'contact', 'company', 'model', 'qty', 'params', 'comment', 'done')
        Lead.objects.bulk_create(Lead(**dict(zip(keys, row))) for row in LEADS)
        self.stdout.write(f'Добавлено заявок: {len(LEADS)}')
