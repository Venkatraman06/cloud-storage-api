from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from storage.models import File
from storage.serializers import FileSerializer

class TrashListView(generics.ListAPIView):
    serializer_class = FileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return File.objects.filter(owner=self.request.user, is_deleted=True)

class RestoreFileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        file_id = request.query_params.get('id')
        if not file_id:
            return Response({'error': 'id parameter is required'}, status=status.HTTP_200_OK)

        file_obj = File.objects.filter(pk=file_id, owner=request.user, is_deleted=True).first()
        if not file_obj:
            return Response({'error': 'Invalid file id'}, status=status.HTTP_200_OK)

        file_obj.is_deleted = False
        file_obj.save()
        return Response({'message': 'File restored successfully'}, status=status.HTTP_200_OK)