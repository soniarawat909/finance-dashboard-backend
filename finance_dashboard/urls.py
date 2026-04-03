from django.urls import path, include
from django.contrib import admin

urlpatterns = [
    path('api/users/', include('users.urls')),
    path('api/records/', include('records.urls')),
    path('api/dashboard/', include('dashboard.urls')),
    path('api-auth/', include('rest_framework.urls')),
    path('admin/', admin.site.urls),
]
