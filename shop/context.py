from .models import Contacts


def contacts(request):
    return {'contacts': Contacts.objects.first()}
