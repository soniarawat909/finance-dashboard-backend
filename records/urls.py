from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FinancialRecordViewSet

router = DefaultRouter()
# Register at the empty prefix so that the project-level include at /api/records/
# maps directly to the viewset endpoints:
#   GET    /api/records/        -> list
#   POST   /api/records/        -> create
#   GET    /api/records/{pk}/   -> retrieve
#   PUT    /api/records/{pk}/   -> update
#   DELETE /api/records/{pk}/   -> destroy
router.register(r'', FinancialRecordViewSet, basename='records')

urlpatterns = [
    path('', include(router.urls)),
]
