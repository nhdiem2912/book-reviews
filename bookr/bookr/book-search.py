from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),              # /
    path('book-search', views.search, name='book-search'),
]
