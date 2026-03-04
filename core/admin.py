from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import FarmerCorner, Alert, Language, Translation

@admin.register(FarmerCorner)
class FarmerCornerAdmin(admin.ModelAdmin):
    list_display = ['title', 'icon', 'order', 'is_active']
    list_filter = ['is_active']
    list_editable = ['order', 'is_active']
    search_fields = ['title', 'description']
    fieldsets = (
        ('ગુજરાતી', {
            'fields': ('title', 'description', 'icon')
        }),
        ('English', {
            'fields': ('title_en', 'description_en'),
            'classes': ('collapse',)
        }),
        ('हिंदी', {
            'fields': ('title_hi', 'description_hi'),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('order', 'is_active')
        }),
    )

@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ['title', 'type', 'is_active', 'created_at']
    list_filter = ['type', 'is_active']
    search_fields = ['title', 'message']
    date_hierarchy = 'created_at'
    fieldsets = (
        ('ગુજરાતી', {
            'fields': ('title', 'message', 'type')
        }),
        ('English', {
            'fields': ('title_en', 'message_en'),
            'classes': ('collapse',)
        }),
        ('हिंदी', {
            'fields': ('title_hi', 'message_hi'),
            'classes': ('collapse',)
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
    )

@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'flag_icon', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'code']

@admin.register(Translation)
class TranslationAdmin(admin.ModelAdmin):
    list_display = ['key', 'language', 'value']
    list_filter = ['language']
    search_fields = ['key', 'value']