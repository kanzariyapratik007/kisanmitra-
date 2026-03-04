from django.urls import path
from . import views

app_name = 'enam'

urlpatterns = [
    # Public pages
    path('lots/', views.lot_list, name='lot_list'),
    path('lot/<str:lot_id>/', views.lot_detail, name='lot_detail'),
    path('market-prices/', views.market_prices, name='market_prices'),

    # Farmer pages
    path('create-lot/', views.create_lot, name='create_lot'),
    path('farmer-lots/', views.farmer_lots, name='farmer_lots'),
    path('close-bidding/<str:lot_id>/', views.close_bidding, name='close_bidding'),

    # Buyer pages
    path('buyer-dashboard/', views.buyer_dashboard, name='buyer_dashboard'),
    
    path('admin/commodities/', views.admin_commodities, name='admin_commodities'),
    path('admin/varieties/', views.admin_varieties, name='admin_varieties'),
    path('admin/apmc/', views.admin_apmc, name='admin_apmc'),
    path('qr-scanner/', views.qr_scanner, name='qr_scanner'),
    path('api/lot-details/<str:lot_id>/', views.api_lot_details, name='api_lot_details'),
    path('admin/update-lot/<int:lot_id>/', views.admin_update_lot, name='admin_update_lot'),
    # Transaction pages
    path('transaction/<int:transaction_id>/', views.transaction_detail, name='transaction_detail'),
    path('confirm-delivery/<int:transaction_id>/', views.confirm_delivery, name='confirm_delivery'),

    # QR Code
    path('lot-qr/<str:lot_id>/', views.get_lot_qr, name='lot_qr'),

    # API
    path('api/commodity-prices/', views.api_commodity_prices, name='api_commodity_prices'),
    path('api/get-varieties/', views.api_get_varieties, name='api_get_varieties'),
]