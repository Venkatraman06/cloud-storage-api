from django.urls import path
from .views import ShareFileView, SharedWithMeView

urlpatterns = [
    path('share/', ShareFileView.as_view(), name='share-file'),
    path('shared-with-me/', SharedWithMeView.as_view(), name='shared-with-me'),
]