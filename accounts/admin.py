from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, FarmerProfile, BuyerProfile

class FarmerProfileInline(admin.StackedInline):
    model = FarmerProfile
    can_delete = False
    verbose_name_plural = 'ખેડૂત પ્રોફાઇલ'
    fieldsets = (
        (None, {
            'fields': ('land_size', 'primary_crops', 'is_verified')
        }),
        ('દસ્તાવેજો', {
            'fields': ('aadhar_number', 'bank_account', 'ifsc_code'),
            'classes': ('collapse',)
        }),
    )

class BuyerProfileInline(admin.StackedInline):
    model = BuyerProfile
    can_delete = False
    verbose_name_plural = 'ખરીદદાર પ્રોફાઇલ'
    fieldsets = (
        (None, {
            'fields': ('company_name', 'gst_number', 'license_number', 'is_verified')
        }),
    )

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'phone_number', 'get_user_type', 'is_verified', 'date_joined']
    list_filter = ['user_type', 'is_staff', 'is_active']  # અહીં is_farmer ને બદલે user_type વાપર્યું
    search_fields = ['username', 'email', 'phone_number', 'first_name', 'last_name']

    fieldsets = UserAdmin.fieldsets + (
        ('વધારાની માહિતી', {
            'fields': ('phone_number', 'address', 'village', 'district', 'state', 'profile_picture', 'user_type')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('વધારાની માહિતી', {
            'fields': ('email', 'phone_number', 'user_type')
        }),
    )

    inlines = [FarmerProfileInline, BuyerProfileInline]

    def get_user_type(self, obj):
        if obj.user_type == 'admin':
            return '👑 એડમિન'
        elif obj.user_type == 'farmer':
            return '👨‍🌾 ખેડૂત'
        elif obj.user_type == 'buyer':
            return '🏢 ખરીદદાર'
        return obj.user_type
    get_user_type.short_description = 'પ્રકાર'
    get_user_type.admin_order_field = 'user_type'

    def is_verified(self, obj):
        if obj.user_type == 'farmer' and hasattr(obj, 'farmer_profile'):
            return obj.farmer_profile.is_verified
        elif obj.user_type == 'buyer' and hasattr(obj, 'buyer_profile'):
            return obj.buyer_profile.is_verified
        return False
    is_verified.boolean = True
    is_verified.short_description = 'વેરિફાઇડ'

@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'land_size', 'primary_crops', 'is_verified']
    list_filter = ['is_verified']
    search_fields = ['user__username', 'user__first_name', 'aadhar_number']
    fieldsets = (
        (None, {
            'fields': ('user', 'land_size', 'primary_crops')
        }),
        ('વેરિફિકેશન', {
            'fields': ('is_verified',)
        }),
        ('બેંક માહિતી', {
            'fields': ('aadhar_number', 'bank_account', 'ifsc_code'),
            'classes': ('collapse',)
        }),
    )

@admin.register(BuyerProfile)
class BuyerProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'company_name', 'gst_number', 'is_verified']
    list_filter = ['is_verified']
    search_fields = ['user__username', 'company_name', 'gst_number']
    fieldsets = (
        (None, {
            'fields': ('user', 'company_name')
        }),
        ('વેરિફિકેશન', {
            'fields': ('is_verified',)
        }),
        ('દસ્તાવેજો', {
            'fields': ('gst_number', 'license_number'),
            'classes': ('collapse',)
        }),
    )