from django import forms
from .models import FarmerLot, LotBid

class LotForm(forms.ModelForm):
    class Meta:
        model = FarmerLot
        fields = [
            'commodity', 'variety', 'quantity', 'unit',
            'moisture', 'foreign_matter', 'damaged_grains', 'weevilled_grains',
            'base_price', 'expected_price', 'reserve_price',
            'trading_type', 'is_public', 'apmc', 'delivery_apmc',
        ]
        widgets = {
            'commodity': forms.Select(attrs={'class': 'form-control'}),
            'variety': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unit': forms.TextInput(attrs={'class': 'form-control'}),
            'moisture': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'foreign_matter': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'damaged_grains': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'weevilled_grains': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'base_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'expected_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'reserve_price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'trading_type': forms.Select(attrs={'class': 'form-control'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'apmc': forms.Select(attrs={'class': 'form-control'}),
            'delivery_apmc': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity <= 0:
            raise forms.ValidationError("Quantity must be greater than 0")
        return quantity

    def clean_base_price(self):
        base_price = self.cleaned_data.get('base_price')
        if base_price <= 0:
            raise forms.ValidationError("Base price must be greater than 0")
        return base_price

class BidForm(forms.ModelForm):
    class Meta:
        model = LotBid
        fields = ['bid_amount', 'quantity', 'buyer_company']
        widgets = {
            'bid_amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'buyer_company': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity <= 0:
            raise forms.ValidationError("Quantity must be greater than 0")
        return quantity