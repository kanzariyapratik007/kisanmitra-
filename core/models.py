from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class FarmerCorner(models.Model):
    title = models.CharField(max_length=200)
    title_hi = models.CharField(max_length=200, blank=True)
    title_gu = models.CharField(max_length=200, blank=True)
    icon = models.CharField(max_length=50, default='fa-seedling')
    description = models.TextField()
    description_hi = models.TextField(blank=True)
    description_gu = models.TextField(blank=True)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

class Alert(models.Model):
    ALERT_TYPES = [
        ('weather', 'Weather'),
        ('market', 'Market'),
        ('government', 'Government'),
    ]

    type = models.CharField(max_length=20, choices=ALERT_TYPES)
    title = models.CharField(max_length=200)
    title_hi = models.CharField(max_length=200, blank=True)
    title_gu = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    message_hi = models.TextField(blank=True)
    message_gu = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class Language(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=50)
    flag_icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Translation(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    key = models.CharField(max_length=200)
    value = models.TextField()

    class Meta:
        unique_together = ['language', 'key']

    def __str__(self):
        return f"{self.language.code}: {self.key}"