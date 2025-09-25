from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('ru.urls')),  # your app
    path('', include('django.contrib.auth.urls')),  # ✅ add this line
]
