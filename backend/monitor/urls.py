from django.urls import path
from . import views

urlpatterns = [
    path("process-data/", views.receive_process_data),
    path("process-data/latest/", views.get_latest_processes),
]
