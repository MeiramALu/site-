from django.db import migrations


def fill(apps, schema_editor):
    # Только если адрес ещё не меняли в админке
    apps.get_model('shop', 'Contacts').objects.filter(address='Республика Казахстан, г. Алматы').update(
        address='г. Алматы, площадь Республики (адрес для примера)')


class Migration(migrations.Migration):
    dependencies = [('shop', '0006_contacts_map')]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
