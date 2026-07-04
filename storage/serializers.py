from rest_framework import serializers
from .models import File, Folder

class FolderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Folder
        fields = ['id', 'name', 'parent_folder', 'created_at']

class FileSerializer(serializers.ModelSerializer):
    class Meta:
        model = File
        fields = ['id', 'name', 'folder', 'size', 'mime_type', 'uploaded_at']

class FileUploadSerializer(serializers.Serializer):
    file = serializers.FileField()