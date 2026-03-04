from django.db import models
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from django.db.models import Q, Count, Sum
from django.core.paginator import Paginator
from datetime import timedelta
import json
import uuid

# મોડેલ્સ ઇમ્પોર્ટ કરો
from .models import (
    FarmerLot, LotBid, Transaction, Commodity,
    Variety, APMC, MarketPrice, FarmerSettlement, PriceTrend
)

# ફોર્મ્સ ઇમ્પોર્ટ કરો
from .forms import LotForm, BidForm

# ડેકોરેટર્સ ઇમ્પોર્ટ કરો
from accounts.decorators import admin_required, farmer_required, buyer_required

# ------------------- LOT LIST -------------------
@login_required
def lot_list(request):
    """Public list of available lots"""
    lots = FarmerLot.objects.filter(
        status='verified',
        is_public=True,
        expiry_date__gt=timezone.now()
    ).select_related('commodity', 'farmer', 'apmc').order_by('-created_at')

    # Apply filters
    commodity_id = request.GET.get('commodity')
    if commodity_id:
        lots = lots.filter(commodity_id=commodity_id)

    apmc_id = request.GET.get('apmc')
    if apmc_id:
        lots = lots.filter(apmc_id=apmc_id)

    search = request.GET.get('search')
    if search:
        lots = lots.filter(
            Q(commodity__name__icontains=search) |
            Q(farmer_name__icontains=search) |
            Q(lot_id__icontains=search)
        )

    # Pagination
    paginator = Paginator(lots, 12)
    page = request.GET.get('page', 1)
    lots = paginator.get_page(page)

    context = {
        'lots': lots,
        'commodities': Commodity.objects.filter(is_active=True),
        'apmcs': APMC.objects.filter(is_active=True),
    }
    return render(request, 'enam/lot_list.html', context)

# ------------------- LOT DETAIL -------------------
@login_required
def lot_detail(request, lot_id):
    """View lot details and bids"""
    lot = get_object_or_404(FarmerLot, lot_id=lot_id)
    bids = lot.bids.all().order_by('-bid_amount')

    # Check if user can bid
    can_bid = (
        request.user.is_authenticated and
        request.user != lot.farmer and
        lot.status == 'verified' and
        lot.expiry_date > timezone.now()
    )

    # Check if user has already bid
    user_bid = None
    if request.user.is_authenticated:
        user_bid = lot.bids.filter(buyer=request.user).first()

    # POST request handle
    if request.method == 'POST' and can_bid:
        form = BidForm(request.POST)
        if form.is_valid():
            bid = form.save(commit=False)
            bid.lot = lot
            bid.buyer = request.user
            bid.buyer_name = request.user.get_full_name() or request.user.username

            # Validation
            highest_bid = bids.first()
            if highest_bid and bid.bid_amount <= highest_bid.bid_amount:
                messages.error(request, f"બિડ રકમ વર્તમાન સૌથી વધુ બિડ ₹{highest_bid.bid_amount} કરતાં વધુ હોવી જોઈએ")
            elif bid.bid_amount < lot.base_price:
                messages.error(request, f"બિડ રકમ બેઝ પ્રાઇસ ₹{lot.base_price} કરતાં ઓછી ન હોઈ શકે")
            elif bid.quantity > lot.quantity:
                messages.error(request, f"જથ્થો ઉપલબ્ધ જથ્થા {lot.quantity} કરતાં વધુ ન હોઈ શકે")
            else:
                bid.save()

                # Update highest bid flag
                lot.bids.update(is_highest=False)
                new_highest = lot.bids.order_by('-bid_amount').first()
                if new_highest:
                    new_highest.is_highest = True
                    new_highest.save(update_fields=['is_highest'])

                messages.success(request, "તમારી બિડ સફળતાપૂર્વક મૂકાઈ ગઈ!")
                return redirect('enam:lot_detail', lot_id=lot_id)
    else:
        form = BidForm()

    context = {
        'lot': lot,
        'bids': bids,
        'form': form,
        'can_bid': can_bid,
        'user_bid': user_bid,
        'highest_bid': bids.first(),
    }
    return render(request, 'enam/lot_detail.html', context)

# ------------------- CREATE LOT -------------------
@login_required
@farmer_required
def create_lot(request):
    """Farmer creates a new lot"""
    if not hasattr(request.user, 'farmer_profile'):
        messages.error(request, "Please complete your farmer profile first")
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = LotForm(request.POST)
        if form.is_valid():
            lot = form.save(commit=False)
            lot.farmer = request.user
            lot.farmer_name = request.user.get_full_name() or request.user.username
            lot.farmer_phone = request.user.phone_number

            if hasattr(request.user, 'farmer_profile') and request.user.farmer_profile:
                lot.farmer_village = request.user.village

            lot.status = 'pending'
            lot.save()

            messages.success(request, f"તમારો લોટ બનાવાયો! લોટ ID: {lot.lot_id}")
            return redirect('enam:farmer_lots')
    else:
        form = LotForm()

    context = {
        'form': form,
        'commodities': Commodity.objects.filter(is_active=True),
        'apmcs': APMC.objects.filter(is_active=True),
    }
    return render(request, 'enam/create_lot.html', context)

# ------------------- FARMER LOTS -------------------
@login_required
@farmer_required
def farmer_lots(request):
    """List of lots created by the farmer"""
    lots = FarmerLot.objects.filter(farmer=request.user).order_by('-created_at')

    # Filter by status
    status = request.GET.get('status', 'all')
    if status != 'all':
        lots = lots.filter(status=status)

    # Statistics
    stats = lots.aggregate(
        total_lots=Count('id'),
        active_lots=Count('id', filter=Q(status='verified')),
        sold_lots=Count('id', filter=Q(status='sold')),
        total_quantity=Sum('quantity', filter=Q(status='sold')),
    )

    context = {
        'lots': lots,
        'stats': stats,
        'status': status,
    }
    return render(request, 'enam/farmer_lots.html', context)

# ------------------- BUYER DASHBOARD -------------------
@login_required
def buyer_dashboard(request):
    """Dashboard for buyers"""
    # Make sure user is buyer
    if request.user.is_farmer:
        messages.warning(request, 'આ પેજ ફક્ત ખરીદદારો માટે છે')
        return redirect('core:home')

    # Get user's bids
    my_bids = LotBid.objects.filter(
        buyer=request.user
    ).select_related(
        'lot',
        'lot__commodity'
    ).order_by('-created_at')

    # Winning bids
    winning_bids = my_bids.filter(is_winning=True)

    # Recommended lots
    recommended_lots = FarmerLot.objects.filter(
        status='verified',
        is_public=True,
        expiry_date__gt=timezone.now()
    ).exclude(
        farmer=request.user
    ).select_related(
        'commodity'
    ).order_by('-created_at')[:6]

    # Statistics
    stats = {
        'total_bids': my_bids.count(),
        'winning_bids': winning_bids.count(),
        'total_spent': winning_bids.aggregate(total=Sum('bid_amount'))['total'] or 0,
    }

    context = {
        'my_bids': my_bids,
        'winning_bids': winning_bids,
        'recommended_lots': recommended_lots,
        'stats': stats,
    }
    return render(request, 'enam/buyer_dashboard.html', context)

# ------------------- CLOSE BIDDING -------------------
@login_required
def close_bidding(request, lot_id):
    """Close bidding and select winning bid"""
    lot = get_object_or_404(FarmerLot, lot_id=lot_id, farmer=request.user)

    if lot.status not in ['verified', 'active']:
        messages.error(request, "This lot is not available for bidding closure")
        return redirect('enam:farmer_lots')

    # Get highest bid
    highest_bid = lot.bids.order_by('-bid_amount').first()

    if not highest_bid:
        # No bids received
        lot.status = 'expired'
        lot.save()
        messages.info(request, "No bids received. Lot marked as expired.")
        return redirect('enam:farmer_lots')

    # Mark as winning bid
    lot.bids.update(is_winning=False)
    highest_bid.is_winning = True
    highest_bid.save()

    # Create transaction
    transaction = Transaction.objects.create(
        lot=lot,
        winning_bid=highest_bid,
        final_price=highest_bid.bid_amount,
        commission_percent=lot.apmc.commission_rate
    )

    lot.status = 'sold'
    lot.save()

    messages.success(request, f"Bidding closed! Winning bid: ₹{highest_bid.bid_amount}")
    return redirect('enam:transaction_detail', transaction_id=transaction.id)

# ------------------- MARKET PRICES -------------------
def market_prices(request):
    """View market prices"""
    commodity_id = request.GET.get('commodity')
    apmc_id = request.GET.get('apmc')

    prices = MarketPrice.objects.all().select_related('commodity', 'apmc')

    if commodity_id:
        prices = prices.filter(commodity_id=commodity_id)
    if apmc_id:
        prices = prices.filter(apmc_id=apmc_id)

    # Pagination
    paginator = Paginator(prices, 20)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    context = {
        'prices': page_obj,
        'commodities': Commodity.objects.filter(is_active=True),
        'apmcs': APMC.objects.filter(is_active=True),
        'is_paginated': page_obj.has_other_pages(),
        'page_obj': page_obj,
        'paginator': paginator,
    }
    return render(request, 'enam/market_prices.html', context)

# ------------------- TRANSACTION DETAIL -------------------
@login_required
def transaction_detail(request, transaction_id):
    """View transaction details"""
    transaction = get_object_or_404(Transaction, id=transaction_id)

    # Check permission
    if request.user != transaction.lot.farmer and request.user != transaction.winning_bid.buyer:
        messages.error(request, "You don't have permission to view this transaction")
        return redirect('core:home')

    context = {
        'transaction': transaction,
        'lot': transaction.lot,
        'winning_bid': transaction.winning_bid,
    }
    return render(request, 'enam/transaction_detail.html', context)

# ------------------- CONFIRM DELIVERY -------------------
@login_required
def confirm_delivery(request, transaction_id):
    """Confirm delivery of goods"""
    transaction = get_object_or_404(Transaction, id=transaction_id)

    if request.user != transaction.winning_bid.buyer:
        messages.error(request, "Only buyer can confirm delivery")
        return redirect('enam:transaction_detail', transaction_id=transaction_id)

    if request.method == 'POST':
        transaction.delivery_date = timezone.now()
        transaction.delivery_status = 'delivered'
        transaction.lot.status = 'delivered'
        transaction.save()
        transaction.lot.save()

        messages.success(request, "Delivery confirmed! Payment will be processed shortly.")

    return redirect('enam:transaction_detail', transaction_id=transaction_id)

# ------------------- GET LOT QR -------------------
@login_required
def get_lot_qr(request, lot_id):
    """Get QR code for lot"""
    lot = get_object_or_404(FarmerLot, lot_id=lot_id)

    if lot.qr_code:
        return redirect(lot.qr_code.url)
    else:
        messages.error(request, "QR code not found")
        return redirect('enam:lot_detail', lot_id=lot_id)

# ------------------- API: COMMODITY PRICES -------------------
def api_commodity_prices(request):
    """API endpoint for commodity prices"""
    commodity_id = request.GET.get('commodity_id')
    apmc_id = request.GET.get('apmc_id')

    prices = MarketPrice.objects.all()

    if commodity_id:
        prices = prices.filter(commodity_id=commodity_id)
    if apmc_id:
        prices = prices.filter(apmc_id=apmc_id)

    data = [{
        'commodity': p.commodity.name,
        'min_price': float(p.min_price),
        'max_price': float(p.max_price),
        'modal_price': float(p.modal_price),
        'date': p.date.strftime('%Y-%m-%d')
    } for p in prices[:10]]

    return JsonResponse(data, safe=False)

# ------------------- API: GET VARIETIES -------------------
def api_get_varieties(request):
    """પાક પ્રમાણે વેરાયટી આપો"""
    commodity_id = request.GET.get('commodity_id')
    if commodity_id:
        varieties = Variety.objects.filter(commodity_id=commodity_id, is_active=True)
        data = [{'id': v.id, 'name': v.name} for v in varieties]
        return JsonResponse(data, safe=False)
    return JsonResponse([], safe=False)

# ------------------- ADMIN: QR SCANNER -------------------
@admin_required
def qr_scanner(request):
    """QR સ્કેનર - ફક્ત એડમિન માટે"""
    return render(request, 'enam/qr_scanner.html')

# ------------------- ADMIN: API LOT DETAILS -------------------
@admin_required
def api_lot_details(request, lot_id):
    """API - લોટની વિગતો મેળવો (જથ્થો અને ગુણવત્તા સાથે)"""
    try:
        lot = FarmerLot.objects.get(lot_id=lot_id)
        data = {
            'success': True,
            'lot': {
                'id': lot.id,
                'lot_id': lot.lot_id,
                'farmer_name': lot.farmer_name,
                'commodity': lot.commodity.name,
                'quantity': float(lot.quantity),
                'original_quantity': float(lot.quantity),
                'unit': lot.unit,
                'base_price': float(lot.base_price),
                'expected_price': float(lot.expected_price) if lot.expected_price else None,
                'status': lot.status,
                'moisture': float(lot.moisture) if lot.moisture else None,
                'foreign_matter': float(lot.foreign_matter) if lot.foreign_matter else None,
                'damaged_grains': float(lot.damaged_grains) if lot.damaged_grains else None,
                'weevilled_grains': float(lot.weevilled_grains) if lot.weevilled_grains else None,
                'grade': lot.grade,
                'admin_note': getattr(lot, 'admin_note', ''),
            }
        }
        return JsonResponse(data)
    except FarmerLot.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Lot not found'}, status=404)

# ------------------- ADMIN: UPDATE LOT -------------------
@admin_required
def admin_update_lot(request, lot_id):
    """એડમિન દ્વારા લોટ અપડેટ - જથ્થો અને ગુણવત્તા"""
    if request.method == 'POST':
        lot = get_object_or_404(FarmerLot, id=lot_id)

        # Quantity update
        quantity = request.POST.get('quantity')
        if quantity:
            try:
                lot.quantity = float(quantity)
            except (ValueError, TypeError):
                pass

        # Unit update
        unit = request.POST.get('unit')
        if unit:
            lot.unit = unit

        # Quality parameters update
        moisture = request.POST.get('moisture')
        if moisture:
            try:
                lot.moisture = float(moisture)
            except (ValueError, TypeError):
                pass

        foreign_matter = request.POST.get('foreign_matter')
        if foreign_matter:
            try:
                lot.foreign_matter = float(foreign_matter)
            except (ValueError, TypeError):
                pass

        damaged_grains = request.POST.get('damaged_grains')
        if damaged_grains:
            try:
                lot.damaged_grains = float(damaged_grains)
            except (ValueError, TypeError):
                pass

        weevilled_grains = request.POST.get('weevilled_grains')
        if weevilled_grains:
            try:
                lot.weevilled_grains = float(weevilled_grains)
            except (ValueError, TypeError):
                pass

        # Grade update
        grade = request.POST.get('grade')
        if grade:
            lot.grade = grade

        # Price update
        base_price = request.POST.get('base_price')
        if base_price:
            try:
                lot.base_price = float(base_price)
            except (ValueError, TypeError):
                pass

        expected_price = request.POST.get('expected_price')
        if expected_price:
            try:
                lot.expected_price = float(expected_price)
            except (ValueError, TypeError):
                pass

        # Status update
        new_status = request.POST.get('status')
        if new_status and new_status in ['pending', 'verified', 'rejected', 'sold', 'expired']:
            lot.status = new_status

        # Admin note
        admin_note = request.POST.get('admin_note')
        if admin_note and hasattr(lot, 'admin_note'):
            lot.admin_note = admin_note

        lot.save()

        messages.success(request, f'લોટ #{lot.lot_id} સફળતાપૂર્વક અપડેટ થયો')
        return redirect('enam:qr_scanner')

    return redirect('enam:qr_scanner')

# ------------------- ADMIN: COMMODITIES -------------------
@admin_required
def admin_commodities(request):
    """એડમિન - પાક મેનેજમેન્ટ"""
    commodities = Commodity.objects.all().order_by('name')

    # Check for edit
    edit_id = request.GET.get('edit')
    edit_commodity = None
    if edit_id:
        try:
            edit_commodity = Commodity.objects.get(id=edit_id)
        except Commodity.DoesNotExist:
            messages.error(request, 'પાક મળ્યો નથી')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            name = request.POST.get('name')
            name_hi = request.POST.get('name_hi')
            name_gu = request.POST.get('name_gu')
            category = request.POST.get('category')

            Commodity.objects.create(
                name=name,
                name_hi=name_hi,
                name_gu=name_gu,
                category=category
            )
            messages.success(request, f'"{name}" પાક ઉમેરાયો')
            return redirect('enam:admin_commodities')

        elif action == 'edit':
            commodity_id = request.POST.get('commodity_id')
            commodity = get_object_or_404(Commodity, id=commodity_id)
            commodity.name = request.POST.get('name')
            commodity.name_hi = request.POST.get('name_hi')
            commodity.name_gu = request.POST.get('name_gu')
            commodity.category = request.POST.get('category')
            commodity.save()
            messages.success(request, f'"{commodity.name}" અપડેટ થયો')
            return redirect('enam:admin_commodities')

        elif action == 'delete':
            commodity_id = request.POST.get('commodity_id')
            commodity = get_object_or_404(Commodity, id=commodity_id)
            name = commodity.name
            commodity.delete()
            messages.success(request, f'"{name}" દૂર કરાયો')
            return redirect('enam:admin_commodities')

    return render(request, 'enam/admin_commodities.html', {
        'commodities': commodities,
        'edit_commodity': edit_commodity
    })

# ------------------- ADMIN: VARIETIES -------------------
@admin_required
def admin_varieties(request):
    """એડમિન - જાત મેનેજમેન્ટ"""
    varieties = Variety.objects.all().select_related('commodity').order_by('commodity__name', 'name')
    commodities = Commodity.objects.all()

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            name = request.POST.get('name')
            commodity_id = request.POST.get('commodity_id')
            grade = request.POST.get('grade')

            Variety.objects.create(
                name=name,
                commodity_id=commodity_id,
                grade=grade
            )
            messages.success(request, f'"{name}" જાત ઉમેરાઈ')
            return redirect('enam:admin_varieties')

        elif action == 'edit':
            variety_id = request.POST.get('variety_id')
            variety = get_object_or_404(Variety, id=variety_id)
            variety.name = request.POST.get('name')
            variety.commodity_id = request.POST.get('commodity_id')
            variety.grade = request.POST.get('grade')
            variety.save()
            messages.success(request, f'"{variety.name}" અપડેટ થઈ')
            return redirect('enam:admin_varieties')

        elif action == 'delete':
            variety_id = request.POST.get('variety_id')
            variety = get_object_or_404(Variety, id=variety_id)
            name = variety.name
            variety.delete()
            messages.success(request, f'"{name}" દૂર કરાઈ')
            return redirect('enam:admin_varieties')

    return render(request, 'enam/admin_varieties.html', {
        'varieties': varieties,
        'commodities': commodities
    })

# ------------------- ADMIN: APMC -------------------
@admin_required
def admin_apmc(request):
    """એડમિન - APMC મેનેજમેન્ટ"""
    apmcs = APMC.objects.all().order_by('state', 'city')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add':
            name = request.POST.get('name')
            code = request.POST.get('code')
            state = request.POST.get('state')
            city = request.POST.get('city')

            APMC.objects.create(
                name=name,
                code=code,
                state=state,
                city=city
            )
            messages.success(request, f'"{name}" APMC ઉમેરાયું')
            return redirect('enam:admin_apmc')

        elif action == 'edit':
            apmc_id = request.POST.get('apmc_id')
            apmc = get_object_or_404(APMC, id=apmc_id)
            apmc.name = request.POST.get('name')
            apmc.code = request.POST.get('code')
            apmc.state = request.POST.get('state')
            apmc.city = request.POST.get('city')
            apmc.save()
            messages.success(request, f'"{apmc.name}" અપડેટ થયું')
            return redirect('enam:admin_apmc')

        elif action == 'delete':
            apmc_id = request.POST.get('apmc_id')
            apmc = get_object_or_404(APMC, id=apmc_id)
            name = apmc.name
            apmc.delete()
            messages.success(request, f'"{name}" દૂર કરાયું')
            return redirect('enam:admin_apmc')

    return render(request, 'enam/admin_apmc.html', {
        'apmcs': apmcs
    })