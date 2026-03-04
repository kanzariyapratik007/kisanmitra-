from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone  # આ લાઇન ઉમેરો
from .models import (
    APMC, Commodity, Variety, FarmerLot,
    LotBid, Transaction, MarketPrice, PriceTrend,
    FarmerSettlement
)

@admin.register(APMC)
class APMCAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'city', 'state', 'commission_rate', 'is_active']
    list_filter = ['state', 'is_active']
    search_fields = ['name', 'code', 'city', 'district']
    list_editable = ['commission_rate', 'is_active']

    fieldsets = (
        ('મૂળભૂત માહિતી', {
            'fields': ('name', 'name_hi', 'name_gu', 'code')
        }),
        ('સ્થળ', {
            'fields': ('state', 'district', 'city', 'address')
        }),
        ('સંપર્ક', {
            'fields': ('phone', 'email')
        }),
        ('સેટિંગ્સ', {
            'fields': ('commission_rate', 'is_active')
        }),
    )

@admin.register(Commodity)
class CommodityAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'hsn_code', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'hsn_code']
    list_editable = ['is_active']

    fieldsets = (
        ('મૂળભૂત માહિતી', {
            'fields': ('name', 'name_hi', 'name_gu', 'category', 'hsn_code')
        }),
        ('મીડિયા', {
            'fields': ('image',)
        }),
        ('સ્ટેટસ', {
            'fields': ('is_active',)
        }),
    )

@admin.register(Variety)
class VarietyAdmin(admin.ModelAdmin):
    list_display = ['name', 'commodity', 'grade', 'min_quantity', 'is_active']
    list_filter = ['commodity', 'is_active']
    search_fields = ['name', 'commodity__name']
    list_editable = ['is_active']

    fieldsets = (
        (None, {
            'fields': ('commodity', 'name', 'name_hi', 'name_gu', 'grade')
        }),
        ('સેટિંગ્સ', {
            'fields': ('min_quantity', 'is_active')
        }),
    )

class LotBidInline(admin.TabularInline):
    model = LotBid
    extra = 0
    readonly_fields = ['buyer', 'bid_amount', 'quantity', 'created_at']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

@admin.register(FarmerLot)
class FarmerLotAdmin(admin.ModelAdmin):
    list_display = ['lot_id', 'farmer_name', 'commodity', 'quantity',
                   'base_price', 'status', 'listing_date', 'qr_code_button']
    list_filter = ['status', 'commodity', 'apmc', 'trading_type']
    search_fields = ['lot_id', 'farmer_name', 'farmer_phone']
    list_editable = ['status']
    readonly_fields = ['lot_id', 'qr_code', 'listing_date', 'created_at', 'updated_at']
    date_hierarchy = 'listing_date'
    inlines = [LotBidInline]

    fieldsets = (
        ('લોટ ID', {
            'fields': ('lot_id', 'qr_code')
        }),
        ('ખેડૂત માહિતી', {
            'fields': ('farmer', 'farmer_name', 'farmer_village', 'farmer_phone')
        }),
        ('પાક માહિતી', {
            'fields': ('commodity', 'variety', 'quantity', 'unit')
        }),
        ('ગુણવત્તા', {
            'fields': ('moisture', 'foreign_matter', 'damaged_grains', 'weevilled_grains', 'grade', 'admin_note')
        }),
        ('ભાવ માહિતી', {
            'fields': ('base_price', 'expected_price', 'reserve_price')
        }),
        ('ટ્રેડિંગ', {
            'fields': ('trading_type', 'is_public')
        }),
        ('સ્થળ', {
            'fields': ('apmc', 'delivery_apmc')
        }),
        ('સ્ટેટસ', {
            'fields': ('status', 'rejection_reason')
        }),
        ('તારીખો', {
            'fields': ('listing_date', 'expiry_date', 'delivery_date', 'settlement_date')
        }),
    )

    actions = ['verify_lots', 'reject_lots', 'mark_as_sold']

    def qr_code_button(self, obj):
        if obj.qr_code:
            return format_html('<a href="{}" target="_blank"><img src="{}" width="30" height="30"/></a>',
                             obj.qr_code.url, obj.qr_code.url)
        return '-'
    qr_code_button.short_description = 'QR કોડ'

    def verify_lots(self, request, queryset):
        updated = queryset.update(status='verified')
        self.message_user(request, f'{updated} લોટ વેરિફાઇડ કર્યા')
    verify_lots.short_description = "સિલેક્ટેડ લોટ વેરિફાઇડ કરો"

    def reject_lots(self, request, queryset):
        updated = queryset.update(status='rejected')
        self.message_user(request, f'{updated} લોટ રિજેક્ટ કર્યા')
    reject_lots.short_description = "સિલેક્ટેડ લોટ રિજેક્ટ કરો"

    def mark_as_sold(self, request, queryset):
        updated = queryset.update(status='sold')
        self.message_user(request, f'{updated} લોટ વેચાયેલા માર્ક કર્યા')
    mark_as_sold.short_description = "સિલેક્ટેડ લોટ વેચાયેલા માર્ક કરો"

@admin.register(LotBid)
class LotBidAdmin(admin.ModelAdmin):
    list_display = ['lot', 'buyer_name', 'bid_amount', 'quantity', 'is_winning', 'created_at']
    list_filter = ['is_winning', 'lot__status']
    search_fields = ['lot__lot_id', 'buyer_name', 'buyer__username']
    readonly_fields = ['created_at']

    fieldsets = (
        (None, {
            'fields': ('lot', 'buyer', 'buyer_name', 'buyer_company')
        }),
        ('બિડ માહિતી', {
            'fields': ('bid_amount', 'quantity')
        }),
        ('સ્ટેટસ', {
            'fields': ('is_highest', 'is_winning')
        }),
        ('તારીખ', {
            'fields': ('created_at',)
        }),
    )

class TransactionSettlementInline(admin.StackedInline):
    model = FarmerSettlement
    extra = 0
    readonly_fields = ['settlement_id', 'settlement_date', 'utr_number']
    can_delete = False

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['lot', 'winning_bid', 'final_price', 'total_amount',
                   'farmer_amount', 'payment_status', 'created_at']
    list_filter = ['payment_status', 'delivery_status']
    search_fields = ['lot__lot_id', 'payment_id']
    readonly_fields = ['created_at']
    inlines = [TransactionSettlementInline]

    fieldsets = (
        ('લોટ માહિતી', {
            'fields': ('lot', 'winning_bid')
        }),
        ('નાણાકીય વિગતો', {
            'fields': ('final_price', 'total_amount', 'commission_percent',
                      'commission_amount', 'platform_fee', 'cgst', 'sgst', 'farmer_amount')
        }),
        ('પેમેન્ટ', {
            'fields': ('payment_id', 'payment_status', 'payment_date')
        }),
        ('ડિલિવરી', {
            'fields': ('delivery_date', 'delivery_location', 'delivery_status')
        }),
        ('સેટલમેન્ટ', {
            'fields': ('settlement_date', 'settlement_status', 'settlement_id')
        }),
    )

    actions = ['mark_payment_done', 'mark_delivered', 'mark_completed']

    def mark_payment_done(self, request, queryset):
        updated = queryset.update(payment_status='payment_done', payment_date=timezone.now())
        self.message_user(request, f'{updated} ટ્રાન્ઝેક્શન માટે પેમેન્ટ ડન માર્ક કર્યા')
    mark_payment_done.short_description = "પેમેન્ટ ડન માર્ક કરો"

    def mark_delivered(self, request, queryset):
        updated = queryset.update(delivery_status='delivered', delivery_date=timezone.now())
        self.message_user(request, f'{updated} ટ્રાન્ઝેક્શન માટે ડિલિવરી ડન માર્ક કરી')
    mark_delivered.short_description = "ડિલિવરી ડન માર્ક કરો"

    def mark_completed(self, request, queryset):
        updated = queryset.update(settlement_status='completed', settlement_date=timezone.now())
        self.message_user(request, f'{updated} ટ્રાન્ઝેક્શન પૂર્ણ માર્ક કર્યા')
    mark_completed.short_description = "ટ્રાન્ઝેક્શન પૂર્ણ માર્ક કરો"

@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = ['commodity', 'apmc', 'modal_price', 'arrival', 'date']
    list_filter = ['commodity', 'apmc', 'date']
    search_fields = ['commodity__name', 'apmc__name']
    date_hierarchy = 'date'

    fieldsets = (
        (None, {
            'fields': ('commodity', 'variety', 'apmc')
        }),
        ('ભાવ', {
            'fields': ('min_price', 'max_price', 'modal_price')
        }),
        ('આવક', {
            'fields': ('arrival', 'date')
        }),
    )

@admin.register(PriceTrend)
class PriceTrendAdmin(admin.ModelAdmin):
    list_display = ['commodity', 'apmc', 'price', 'date']
    list_filter = ['commodity', 'apmc']
    date_hierarchy = 'date'

    fieldsets = (
        (None, {
            'fields': ('commodity', 'apmc', 'date', 'price')
        }),
    )

@admin.register(FarmerSettlement)
class FarmerSettlementAdmin(admin.ModelAdmin):
    list_display = ['farmer', 'transaction', 'amount', 'settlement_date', 'status', 'utr_number']
    list_filter = ['status']
    search_fields = ['farmer__username', 'settlement_id', 'utr_number']
    readonly_fields = ['settlement_id', 'settlement_date']

    fieldsets = (
        ('મૂળભૂત', {
            'fields': ('farmer', 'transaction', 'amount')
        }),
        ('સેટલમેન્ટ', {
            'fields': ('settlement_id', 'settlement_date', 'status', 'utr_number')
        }),
        ('બેંક', {
            'fields': ('bank_account', 'ifsc_code')
        }),
        ('પુરાવો', {
            'fields': ('payment_proof',)
        }),
    )

    actions = ['mark_completed', 'mark_failed']

    def mark_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} સેટલમેન્ટ પૂર્ણ માર્ક કર્યા')
    mark_completed.short_description = "સેટલમેન્ટ પૂર્ણ માર્ક કરો"

    def mark_failed(self, request, queryset):
        updated = queryset.update(status='failed')
        self.message_user(request, f'{updated} સેટલમેન્ટ ફેઇલ માર્ક કર્યા')
    mark_failed.short_description = "સેટલમેન્ટ ફેઇલ માર્ક કરો"