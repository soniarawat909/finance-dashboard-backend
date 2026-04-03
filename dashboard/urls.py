from django.urls import path

from .views import DashboardSummaryView, DashboardCategorySummaryView

app_name = "dashboard"

urlpatterns = [
    # GET /api/dashboard/summary/  -> accessible by viewer, analyst, admin
    path("summary/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    # GET /api/dashboard/category-summary/ -> accessible by analyst, admin
    path("category-summary/", DashboardCategorySummaryView.as_view(), name="dashboard-category-summary"),
]
