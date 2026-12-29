from django.contrib import admin
from django.utils.html import format_html

from .models import Brand, Category, Client, Contacts, Document, Item, Lead, Product


class ProductInline(admin.TabularInline):
    model = Product
    extra = 0
    fields = ['name', 'slug', 'description', 'kind', 'order']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'order']
    list_editable = ['order']
    inlines = [ProductInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'kind', 'order']
    list_filter = ['category']
    list_editable = ['order']
    search_fields = ['name', 'description']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['photo', 'name', 'product', 'featured', 'is_demo']
    list_display_links = ['photo', 'name']
    list_editable = ['featured']
    list_filter = ['is_demo', 'featured', 'product__category']
    list_select_related = ['product']
    search_fields = ['name', 'summary', 'description']
    prepopulated_fields = {'slug': ['name']}

    @admin.display(description='фото')
    def photo(self, obj):
        return format_html('<img src="{}" width="80" alt="">', obj.image.url) if obj.image else 'нет'


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'country', 'description', 'order']
    list_editable = ['order']
    list_filter = ['country']
    search_fields = ['name', 'description']


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'city', 'featured', 'order']
    list_editable = ['featured', 'order']
    list_filter = ['industry', 'featured']
    search_fields = ['name', 'supplied']


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'kind', 'issuer', 'year', 'has_file', 'order']
    list_editable = ['order']
    list_filter = ['kind']

    @admin.display(description='файл', boolean=True)
    def has_file(self, obj):
        return bool(obj.file)


@admin.register(Contacts)
class ContactsAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return not Contacts.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ['created', 'subject', 'name', 'contact', 'company', 'done']
    list_filter = ['done', 'created']
    list_editable = ['done']
    search_fields = ['name', 'contact', 'company', 'comment', 'params']
    readonly_fields = ['created']
