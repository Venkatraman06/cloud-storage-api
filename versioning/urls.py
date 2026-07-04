from django.urls import path
from .views import FileVersionListView

urlpatterns = [
    path('versions/<int:file_id>/', FileVersionListView.as_view(), name='file-versions'),
]