from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    USER_TYPES = (
        ('admin', 'એડમિન'),
        ('farmer', 'ખેડૂત'),
        ('buyer', 'ખરીદદાર'),
    )

    user_type = models.CharField(max_length=10, choices=USER_TYPES, default='farmer')
    phone_number = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    village = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.get_user_type_display()})"

    @property
    def is_farmer(self):
        return self.user_type == 'farmer'

    @property
    def is_buyer(self):
        return self.user_type == 'buyer'

    @property
    def is_admin_user(self):
        return self.user_type == 'admin' or self.is_superuser

class FarmerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer_profile')
    land_size = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    primary_crops = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    aadhar_number = models.CharField(max_length=12, blank=True)
    bank_account = models.CharField(max_length=20, blank=True)
    ifsc_code = models.CharField(max_length=11, blank=True)

    def __str__(self):
        return f"{self.user.username} (ખેડૂત)"

class BuyerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='buyer_profile')
    company_name = models.CharField(max_length=200)
    gst_number = models.CharField(max_length=15, blank=True)
    license_number = models.CharField(max_length=50, blank=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return self.company_name