import re

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_safe

from .forms import QuestionForm, QuoteForm
from .models import Brand, Category, Item, Product
from .params import FIELDS


def stem(text):
    """Слова запроса без окончаний, чтобы «насосы» находили «насос»."""
    words = text.lower().replace('ё', 'е').split()
    return [re.sub('[аеиоуыэюяьй]+$', '', w) if len(w) > 4 else w for w in words]


def categories():
    return Category.objects.prefetch_related('products__items')


def home(request):
    form = QuestionForm(request.POST or None)
    if request.method == 'POST':
        if form.is_spam:
            return redirect('sent')
        if form.is_valid():
            form.instance.subject = 'Вопрос с сайта'
            form.save()
            return redirect('sent')
    return render(request, 'shop/home.html', {
        'categories': categories(), 'items': Item.objects.filter(featured=True).select_related('product')[:8], 'brands': Brand.objects.all(), 'form': form,
    })


@require_safe
def catalog(request):
    return render(request, 'shop/catalog.html', {
        'categories': categories(), 'has_demo': Item.objects.filter(is_demo=True).exists(),
    })


@require_safe
def item(request, slug):
    obj = get_object_or_404(Item.objects.select_related('product__category'), slug=slug)
    related = Item.objects.filter(product__category=obj.product.category).exclude(pk=obj.pk).select_related('product')
    return render(request, 'shop/item.html', {'item': obj, 'related': related[:4]})


def quote(request):
    form = QuoteForm(request.POST or None, initial={'model': request.GET.get('model', '')[:150]})
    slug = request.POST.get('type') or request.GET.get('item', '')
    # Без товара в каталоге заявка считается запросом на запчасть
    product = Product.objects.filter(slug=slug).first()
    names = FIELDS[product.kind if product else 'part']
    values = {n: request.POST.get('param:' + n, '').strip()[:300] for n in names}
    if request.method == 'POST':
        if form.is_spam:
            return redirect('sent')
        if form.is_valid():
            form.instance.subject = product.name if product else 'Запасные части'
            form.instance.params = '\n'.join(f'{n}: {v}' for n, v in values.items() if v)
            form.save()
            return redirect('sent')
    return render(request, 'shop/quote.html', {
        'categories': categories(), 'form': form, 'selected': product.slug if product else '',
        'fields': FIELDS, 'values': values,
    })


@require_safe
def sent(request):
    return render(request, 'shop/sent.html')


@require_safe
def search(request):
    """Подсказки для поиска в шапке."""
    words = stem(request.GET.get('q', '')[:100])
    results = []
    if words:
        # Фильтр на Python: SQLite не умеет искать кириллицу без учёта регистра
        for obj in Item.objects.select_related('product__category'):
            text = f'{obj.name} {obj.summary} {obj.product.name} {obj.product.category.name}'.lower().replace('ё', 'е')
            if all(w in text for w in words):
                in_name = all(w in obj.name.lower().replace('ё', 'е') for w in words)
                results.append((not in_name, len(results), obj))
        results.sort(key=lambda r: r[:2])
    return JsonResponse({'total': len(results), 'items': [
        {'name': o.name, 'type': o.product.name, 'url': o.get_absolute_url(), 'image': o.image.url if o.image else ''}
        for _, _, o in results[:6]]})
