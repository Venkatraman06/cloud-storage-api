from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import SharedFile
from .serializers import SharedFileSerializer
from storage.models import File

class ShareFileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        file_id = request.data.get('file_id')
        shared_with_id = request.data.get('shared_with_id')
        permission = request.data.get('permission', 'view')
        expiry = request.data.get('expiry', None)

        file_obj = get_object_or_404(File, id=file_id, owner=request.user)

        share = SharedFile.objects.create(
            file=file_obj,
            shared_by=request.user,
            shared_with_id=shared_with_id,
            permission=permission,
            expiry=expiry
        )
        return Response(SharedFileSerializer(share).data, status=status.HTTP_201_CREATED)

class SharedWithMeView(generics.ListAPIView):
    serializer_class = SharedFileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return SharedFile.objects.filter(shared_with=self.request.user)