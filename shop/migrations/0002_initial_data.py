from django.db import migrations

# раздел: (адрес, название, значок, [(адрес, название, поля, описание)])
CATEGORIES = [('kip',
  'Контрольно-измерительные приборы',
  '<circle cx="46" cy="30" r="24"/><path d="M46 54v18M30 72h32"/><path class="o" d="M46 30l12-12"/><path d="M30 30h4M58 30h4M46 14v4"/>',
  [('rashod', 'Расход', 'meter', 'Электромагнитные, массовые, ультразвуковые и вихревые расходомеры для жидкостей, пара и газов.'),
   ('uroven', 'Уровень', 'meter', 'Радарные, ёмкостные, вибрационные и гидростатические датчики для резервуаров и бункеров.'),
   ('davlenie', 'Давление', 'meter', 'Преобразователи давления и перепада, манометры, разделители сред.'),
   ('temperatura', 'Температура', 'meter', 'Термопреобразователи, термометры сопротивления, гильзы и вторичные преобразователи.'),
   ('analiz', 'Анализ', 'meter', 'Измерение pH, проводимости, мутности и растворённого кислорода, пробоотборники.')]),
 ('tech',
  'Технологическое оборудование',
  '<rect x="16" y="8" width="60" height="60"/><path class="o" d="M4 56h12l12-36 12 36 12-36 12 36 12-36h12"/>',
  [('teploobmen', 'Теплообменное оборудование', 'heat', 'Пластинчатые и кожухотрубные теплообменники, пластины и уплотнения к ним.'),
   ('nasosy', 'Насосы', 'pump', 'Центробежные, роторные, дозирующие и погружные насосы, торцевые уплотнения и ремкомплекты.'),
   ('klapany', 'Клапаны', 'valve', 'Санитарные клапаны и затворы для пищевых и фармацевтических линий.'),
   ('dekantery', 'Декантеры', 'sep', 'Горизонтальные центрифуги для разделения суспензий и обезвоживания осадка.'),
   ('separatory', 'Сепараторы', 'sep', 'Тарельчатые сепараторы для осветления, очистки и разделения жидкостей.'),
   ('emkosti', 'Ёмкостное оборудование', 'tank', 'Резервуары, смесители и танки из нержавеющей стали под параметры вашего процесса.'),
   ('proekty', 'Проектные решения', 'project', 'Узлы и установки под задачу: пастеризация, мойка, дозирование, подготовка сред.')]),
 ('truby',
  'Трубопроводное оборудование',
  '<path d="M10 34v36l36-18 36 18V34L46 52z"/><path class="o" d="M46 52V26M26 26a20 18 0 0 1 40 0z"/>',
  [('reguliruyuschaya',
    'Регулирующая арматура',
    'valve',
    'Регулирующие клапаны с пневматическим и электрическим приводом, позиционеры, регуляторы.'),
   ('zapornaya', 'Запорная арматура', 'valve', 'Шаровые краны, дисковые затворы, задвижки и запорные вентили.'),
   ('predohranitelnaya',
    'Предохранительная арматура',
    'valve',
    'Предохранительные, перепускные и обратные клапаны для защиты систем от превышения давления.'),
   ('kondensat',
    'Конденсатоотводчики',
    'valve',
    'Поплавковые, термостатические и термодинамические конденсатоотводчики для паровых систем.'),
   ('filtry', 'Фильтры', 'valve', 'Сетчатые, картриджные и мешочные фильтры, сменные элементы.')]),
 ('electro',
  'Электротехническое оборудование',
  '<circle cx="60" cy="38" r="26"/><path d="M50 48V28l10 12 10-12v20"/><path class="o" d="M4 26h32M4 38h30M4 50h32"/>',
  [('kontrollery', 'Контроллеры и логические модули', 'electric', 'ПЛК, модули ввода-вывода, блоки питания и коммуникационные модули.'),
   ('chastotniki', 'Преобразователи частоты', 'electric', 'Частотные преобразователи для насосов, вентиляторов и конвейеров.'),
   ('plavnyj-pusk', 'Устройства плавного пуска', 'electric', 'Снижение пусковых токов и механических ударов при запуске двигателей.'),
   ('paneli', 'Панели', 'electric', 'Операторские панели и дисплеи для управления оборудованием.'),
   ('privody', 'Электроприводы', 'electric', 'Электродвигатели, мотор-редукторы и приводы арматуры.')])]

BRANDS = ['Alfa Laval', 'Endress+Hauser', 'Siemens', 'Grundfos', 'Danfoss', 'Festo', 'Schneider Electric', 'ABB',
 'WIKA', 'SAMSON', 'KSB', 'Wilo', 'Bray', 'ARI-Armaturen', 'ifm', 'SICK', 'JUMO', 'Pepperl+Fuchs', 'Parker',
 'Honeywell', 'Donaldson', 'Allen-Bradley']


def fill(apps, schema_editor):
    Category = apps.get_model('shop', 'Category')
    Product = apps.get_model('shop', 'Product')
    for i, (slug, name, icon, items) in enumerate(CATEGORIES, 1):
        category = Category.objects.create(slug=slug, name=name, icon=icon, order=i)
        for j, (p_slug, p_name, kind, description) in enumerate(items, 1):
            Product.objects.create(category=category, slug=p_slug, name=p_name, kind=kind, description=description, order=j)
    Brand = apps.get_model('shop', 'Brand')
    for i, name in enumerate(BRANDS, 1):
        Brand.objects.create(name=name, order=i)
    # Телефон и адрес: заглушки, меняются в админке
    apps.get_model('shop', 'Contacts').objects.create(
        phone='+7 (700) 000-00-00', email='info@technivex.kz', address='Республика Казахстан, г. Алматы')


class Migration(migrations.Migration):
    dependencies = [('shop', '0001_initial')]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
