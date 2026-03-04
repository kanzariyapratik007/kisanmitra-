from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
import qrcode
from io import BytesIO
from django.core.files import File
import uuid
from datetime import timedelta
from django.utils import timezone

User = get_user_model()

class APMC(models.Model):
    """Agricultural Produce Market Committee"""
    name = models.CharField(max_length=200)
    name_hi = models.CharField(max_length=200, blank=True)
    name_gu = models.CharField(max_length=200, blank=True)
    code = models.CharField(max_length=50, unique=True)
    state = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=1.00,
        help_text="Commission rate in percentage (default 1%)"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.city}"

    class Meta:
        verbose_name = "APMC"
        verbose_name_plural = "APMCs"

class Commodity(models.Model):
    """Commodities available in e-NAM"""
    CATEGORY_CHOICES = [
        ('cereals', 'Cereals'),
        ('pulses', 'Pulses'),
        ('oilseeds', 'Oilseeds'),
        ('vegetables', 'Vegetables'),
        ('fruits', 'Fruits'),
        ('spices', 'Spices'),
        ('others', 'Others'),
    ]

    name = models.CharField(max_length=200)
    name_hi = models.CharField(max_length=200, blank=True)
    name_gu = models.CharField(max_length=200, blank=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    hsn_code = models.CharField(max_length=20, blank=True)
    image = models.ImageField(upload_to='commodities/', null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Commodities"

class Variety(models.Model):
    """Commodity varieties"""
    commodity = models.ForeignKey(Commodity, on_delete=models.CASCADE, related_name='varieties')
    name = models.CharField(max_length=200)
    name_hi = models.CharField(max_length=200, blank=True)
    name_gu = models.CharField(max_length=200, blank=True)
    grade = models.CharField(max_length=100, blank=True)
    min_quantity = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.commodity.name} - {self.name}"

class FarmerLot(models.Model):
    """Farmer's lot listing in e-NAM"""
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('pending', 'Pending Verification'),
        ('verified', 'Verified & Active'),
        ('rejected', 'Rejected'),
        ('active', 'Active'),
        ('sold', 'Sold'),
        ('delivered', 'Delivered'),
        ('settled', 'Settled'),
        ('expired', 'Expired'),
    ]

    TRADING_TYPE = [
        ('public', 'Public Auction'),
        ('private', 'Private Negotiation'),
    ]

    # Farmer details
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lots')
    farmer_name = models.CharField(max_length=200)
    farmer_village = models.CharField(max_length=200, blank=True)
    farmer_phone = models.CharField(max_length=15)

    # Lot details
    lot_id = models.CharField(max_length=50, unique=True, editable=False)
    commodity = models.ForeignKey(Commodity, on_delete=models.PROTECT)
    variety = models.ForeignKey(Variety, on_delete=models.PROTECT, null=True, blank=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    unit = models.CharField(max_length=20, default="Quintal")

    # Quality parameters
    moisture = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    foreign_matter = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    damaged_grains = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weevilled_grains = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    grade = models.CharField(max_length=50, blank=True)
    admin_note = models.TextField(blank=True, help_text="એડમિન દ્વારા નોંધ")

    # Price details
    base_price = models.DecimalField(max_digits=10, decimal_places=2)  # Minimum price
    expected_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    reserve_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    # Trading
    trading_type = models.CharField(max_length=20, choices=TRADING_TYPE, default='public')
    is_public = models.BooleanField(default=True)

    # Location
    apmc = models.ForeignKey(APMC, on_delete=models.PROTECT, related_name='listing_lots')
    delivery_apmc = models.ForeignKey(APMC, on_delete=models.PROTECT, related_name='delivery_lots', null=True, blank=True)

    # Dates
    listing_date = models.DateTimeField(auto_now_add=True)
    expiry_date = models.DateTimeField()
    delivery_date = models.DateTimeField(null=True, blank=True)
    settlement_date = models.DateTimeField(null=True, blank=True)

    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    qr_code = models.ImageField(upload_to='lot_qrcodes/', null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    # Tracking
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.lot_id:
            # Generate unique lot ID
            year = timezone.now().strftime('%y')
            month = timezone.now().strftime('%m')
            random_part = uuid.uuid4().hex[:6].upper()
            self.lot_id = f"LOT{year}{month}{random_part}"

        if not self.expiry_date:
            self.expiry_date = timezone.now() + timedelta(days=7)

        super().save(*args, **kwargs)

        # Generate QR code after save
        if not self.qr_code:
            self.generate_qr_code()
            super().save(update_fields=['qr_code'])

    def generate_qr_code(self):
        """Generate QR code for the lot"""
        # QR કોડમાં URL ઉમેરો જેથી મોબાઇલ સ્કેન કરી શકે
        base_url = "http://127.0.0.1:8000"  # પ્રોડક્શનમાં તમારું ડોમેન
        lot_url = f"{base_url}/enam/lot/{self.lot_id}/"

        qr_data = f"""{lot_url}

KisanMitra e-NAM
Lot ID: {self.lot_id}
Farmer: {self.farmer_name}
Commodity: {self.commodity.name}
Quantity: {self.quantity} {self.unit}
APMC: {self.apmc.name}
Status: {self.get_status_display()}
Base Price: ₹{self.base_price}
Listed: {self.listing_date.strftime('%d-%m-%Y')}
"""

        qr = qrcode.QRCode(
            version=1,
            box_size=10,
            border=5
        )
        qr.add_data(qr_data)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Save QR code
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        filename = f"lot_{self.lot_id}.png"
        self.qr_code.save(filename, File(buffer), save=False)

    def get_current_highest_bid(self):
        """Get current highest bid"""
        highest = self.bids.order_by('-bid_amount').first()
        return highest.bid_amount if highest else self.base_price

    def get_total_bids(self):
        return self.bids.count()

    def __str__(self):
        return f"{self.lot_id} - {self.commodity.name}"

class LotBid(models.Model):
    """Bids on farmer's lots"""
    lot = models.ForeignKey(FarmerLot, on_delete=models.CASCADE, related_name='bids')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bids')
    buyer_name = models.CharField(max_length=200)
    buyer_company = models.CharField(max_length=200, blank=True)
    bid_amount = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    quantity = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    is_highest = models.BooleanField(default=False)
    is_winning = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-bid_amount']

    def save(self, *args, **kwargs):
        # પહેલા બિડ સેવ કરો
        super().save(*args, **kwargs)

        # બધી બિડમાંથી is_highest ફ્લેગ દૂર કરો
        self.lot.bids.update(is_highest=False)

        # સૌથી વધુ બિડ શોધો અને તેને is_highest = True કરો
        highest_bid = self.lot.bids.order_by('-bid_amount').first()
        if highest_bid:
            # ફક્ત is_highest ફીલ્ડ અપડેટ કરો, બીજું કંઈ નહીં
            LotBid.objects.filter(pk=highest_bid.pk).update(is_highest=True)

    def __str__(self):
        return f"Bid on {self.lot.lot_id}: ₹{self.bid_amount}"

class Transaction(models.Model):
    """Completed transactions"""
    TRANSACTION_STATUS = [
        ('pending', 'Pending'),
        ('payment_done', 'Payment Done'),
        ('delivered', 'Delivered'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    lot = models.OneToOneField(FarmerLot, on_delete=models.CASCADE, related_name='transaction')
    winning_bid = models.ForeignKey(LotBid, on_delete=models.PROTECT)

    # Financial details
    final_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission_percent = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    commission_amount = models.DecimalField(max_digits=10, decimal_places=2)
    platform_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cgst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sgst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    farmer_amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Payment tracking
    payment_id = models.CharField(max_length=100, blank=True)
    payment_status = models.CharField(max_length=20, default='pending')
    payment_date = models.DateTimeField(null=True, blank=True)

    # Delivery tracking
    delivery_date = models.DateTimeField(null=True, blank=True)
    delivery_location = models.CharField(max_length=500, blank=True)
    delivery_status = models.CharField(max_length=20, default='pending')

    # Settlement
    settlement_date = models.DateTimeField(null=True, blank=True)
    settlement_status = models.CharField(max_length=20, default='pending')
    settlement_id = models.CharField(max_length=100, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def calculate_amounts(self):
        """Calculate all amounts"""
        self.total_amount = self.final_price * self.lot.quantity
        self.commission_amount = (self.total_amount * self.commission_percent) / 100
        self.farmer_amount = self.total_amount - self.commission_amount - self.platform_fee - self.cgst - self.sgst

    def save(self, *args, **kwargs):
        self.calculate_amounts()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Transaction for {self.lot.lot_id}"

class MarketPrice(models.Model):
    """Current market prices"""
    commodity = models.ForeignKey(Commodity, on_delete=models.CASCADE)
    variety = models.ForeignKey(Variety, on_delete=models.CASCADE, null=True, blank=True)
    apmc = models.ForeignKey(APMC, on_delete=models.CASCADE)
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    modal_price = models.DecimalField(max_digits=10, decimal_places=2)
    arrival = models.DecimalField(max_digits=10, decimal_places=2, help_text="Arrival in quintals")
    date = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.commodity.name} - ₹{self.modal_price}"

class PriceTrend(models.Model):
    """Price trends for analytics"""
    commodity = models.ForeignKey(Commodity, on_delete=models.CASCADE)
    apmc = models.ForeignKey(APMC, on_delete=models.CASCADE)
    date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        ordering = ['date']
        unique_together = ['commodity', 'apmc', 'date']

    def __str__(self):
        return f"{self.commodity.name} on {self.date}"

class FarmerSettlement(models.Model):
    """Farmer payment settlements"""
    farmer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='settlements')
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    settlement_date = models.DateTimeField()
    settlement_id = models.CharField(max_length=100, unique=True)
    bank_account = models.CharField(max_length=50)
    ifsc_code = models.CharField(max_length=20)
    status = models.CharField(max_length=20, default='pending')
    utr_number = models.CharField(max_length=50, blank=True)
    payment_proof = models.FileField(upload_to='settlements/', null=True, blank=True)

    def __str__(self):
        return f"Settlement for {self.farmer.username} - ₹{self.amount}"