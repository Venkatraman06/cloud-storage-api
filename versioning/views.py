from rest_framework import generics, permissions
from .models import FileVersion
from .serializers import FileVersionSerializer
from storage.models import File
from django.shortcuts import get_object_or_404

class FileVersionListView(generics.ListAPIView):
    serializer_class = FileVersionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        file_id = self.kwargs['file_id']
        file_obj = get_object_or_404(File, id=file_id, owner=self.request.user)
        return FileVersion.objects.filter(file=file_obj)