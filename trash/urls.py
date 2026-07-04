from django.urls import path
from .views import TrashListView, RestoreFileView

urlpatterns = [
    path('trash/', TrashListView.as_view(), name='trash-list'),
    path('trash/restore/', RestoreFileView.as_view(), name='restore-file'),
]