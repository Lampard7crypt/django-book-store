from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    path('', views.book_list_view, name='list'),
    path('<int:pk>/', views.book_detail_view, name='detail'),
    path('<int:pk>/edit/', views.book_edit_view, name='edit'),
    path('<int:pk>/delete/', views.book_delete_view, name='delete'),
    path('<int:pk>/rate/', views.rate_book_view, name='rate'),
    path('<int:pk>/download/<str:fmt>/', views.download_book_view, name='download'),
    path('post/', views.post_book_view, name='post'),
    path('genre/<slug:slug>/', views.genre_view, name='genre'),
]
