from django.contrib import admin
from django.urls import path, include  # <--- Make sure 'include' is imported

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('scanner.urls')), # <--- This points the homepage to your scanner app
]