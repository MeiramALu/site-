from django.apps import AppConfig


class ShopConfig(AppConfig):
    name = 'shop'
    verbose_name = 'Сайт'

    def ready(self):
        from . import notify  # noqa: F401  подключает отправку заявок на почту и в таблицу
