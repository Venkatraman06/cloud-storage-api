from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import FileResponse, request
from django.shortcuts import get_object_or_404
from .serializers import FileSerializer, FolderSerializer, FileUploadSerializer
from rest_framework.parsers import MultiPartParser, FormParser
import os

from .models import File, Folder
from .serializers import FileSerializer, FolderSerializer

class FolderListCreateView(generics.ListCreateAPIView):
    serializer_class = FolderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Folder.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

class FolderDeleteView(generics.DestroyAPIView):
    serializer_class = FolderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Folder.objects.filter(owner=self.request.user)

class FileUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = FileUploadSerializer

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)

        folder_id = request.data.get('folder_id')
        folder = None
        if folder_id:
            folder = get_object_or_404(Folder, id=folder_id, owner=request.user)

        user = request.user
        if user.storage_used + file.size > user.storage_limit:
            return Response({'error': 'Storage quota exceeded'}, status=status.HTTP_400_BAD_REQUEST)

        # Check if file with same name exists → create new version
        existing = File.objects.filter(owner=user, name=file.name, folder=folder, is_deleted=False).first()

        file_obj = File.objects.create(
            owner=user,
            folder=folder,
            name=file.name,
            file_path=file,
            size=file.size,
            mime_type=file.content_type,
        )

        # Save version history
        if existing:
            from versioning.models import FileVersion
            last_version = existing.versions.count()
            FileVersion.objects.create(
                file=existing,
                version_number=last_version + 1,
                file_path=existing.file_path
            )

        # Update quota
        user.storage_used += file.size
        user.save()

        return Response(FileSerializer(file_obj).data, status=status.HTTP_201_CREATED)

class FileListView(generics.ListAPIView):
    serializer_class = FileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return File.objects.filter(owner=self.request.user, is_deleted=False)

class FileDownloadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        file_obj = get_object_or_404(File, pk=pk, owner=request.user, is_deleted=False)
        response = FileResponse(file_obj.file_path.open('rb'), as_attachment=True, filename=file_obj.name)
        return response

class FileDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        file_id = request.query_params.get('id')
        if not file_id:
            return Response({'error': 'id parameter is required'}, status=status.HTTP_200_OK)

        file_obj = File.objects.filter(pk=file_id, owner=request.user, is_deleted=False).first()
        if not file_obj:
            return Response({'error': 'Invalid file id'}, status=status.HTTP_200_OK)

        file_obj.is_deleted = True
        file_obj.save()
        return Response({'message': 'File moved to trash'}, status=status.HTTP_200_OK)