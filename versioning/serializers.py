from rest_framework import serializers
from .models import FileVersion

class FileVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileVersion
        fields = ['id', 'file', 'version_number', 'file_path', 'created_at']