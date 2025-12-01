from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls')),
    path('books/', include('books.urls')),
    path('', include('core.urls')),
    
    # User profiles at the root level (e.g. /username/)
    # Keep these at the end so they don't override other routes
    path('<str:username>/', accounts_views.profile_view, name='profile'),
    path('<str:username>/edit/', accounts_views.edit_profile_view, name='edit_profile'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
