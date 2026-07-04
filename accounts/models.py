from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    storage_used = models.BigIntegerField(default=0)
    storage_limit = models.BigIntegerField(default=1073741824)  # 1GB in bytes

    def __str__(self):
        return self.email