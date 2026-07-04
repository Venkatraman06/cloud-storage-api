from django.urls import path
from .views import (
    FolderListCreateView, FolderDeleteView,
    FileUploadView, FileListView,
    FileDownloadView, FileDeleteView
)

urlpatterns = [
    path('folders/', FolderListCreateView.as_view(), name='folder-list-create'),
    path('folders/<int:pk>/', FolderDeleteView.as_view(), name='folder-delete'),
    path('upload/', FileUploadView.as_view(), name='file-upload'),
    path('files/', FileListView.as_view(), name='file-list'),
    path('download/<int:pk>/', FileDownloadView.as_view(), name='file-download'),
    path('files/delete/', FileDeleteView.as_view(), name='file-delete'),
]