from django.db import models
from accounts.models import User
from storage.models import File

class SharedFile(models.Model):
    PERMISSION_CHOICES = [('view', 'View'), ('edit', 'Edit')]

    file = models.ForeignKey(File, on_delete=models.CASCADE, related_name='shares')
    shared_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_by')
    shared_with = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shared_with')
    permission = models.CharField(max_length=10, choices=PERMISSION_CHOICES, default='view')
    expiry = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.file.name} → {self.shared_with.email}"