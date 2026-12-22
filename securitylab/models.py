"""Sample data for the isolated SQL injection demonstration.

This table is completely separate from the real application tables: it holds
fake names only and never any real account or patient information.
"""
from django.db import models


class LabUser(models.Model):
    username = models.CharField(max_length=40)
    full_name = models.CharField(max_length=60)
    role = models.CharField(max_length=20)
    fake_secret = models.CharField(max_length=40)

    class Meta:
        verbose_name = "Lab sample record"
        verbose_name_plural = "Lab sample records"

    def __str__(self):
        return self.username
