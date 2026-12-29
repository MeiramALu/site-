from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path

from shop import views

admin.site.site_header = admin.site.site_title = 'Technivex'
admin.site.index_title = 'Управление сайтом'

urlpatterns = [
    path('', views.home, name='home'),
    path('catalog/', views.catalog, name='catalog'),
    path('catalog/<slug:slug>/', views.item, name='item'),
    path('search/', views.search, name='search'),
    path('request/', views.quote, name='quote'),
    path('sent/', views.sent, name='sent'),
    path('brands/', views.brands, name='brands'),
    path('clients/', views.clients, name='clients'),
    path('docs/', views.docs, name='docs'),
    path('about/', views.about, name='about'),
    path('admin/', admin.site.urls),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)  # на сервере /media/ отдаёт nginx
