from .models import Category, Client, Contacts, Document


def contacts(request):
    # Разделы нужны выпадающему меню каталога в шапке
    # Клиенты и документы показываем, только когда в админке есть настоящие записи
    return {'contacts': Contacts.objects.first(), 'menu': Category.objects.prefetch_related('products'),
            'has_clients': Client.objects.exists(), 'has_docs': Document.objects.exists()}
