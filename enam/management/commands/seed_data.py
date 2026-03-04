from django.core.management.base import BaseCommand
from enam.models import APMC, Commodity, Variety, FarmerCorner
from accounts.models import User

class Command(BaseCommand):
    help = 'Seed initial data'

    def handle(self, *args, **kwargs):
        # Create APMCs
        apmcs = [
            {'name': 'APMC Ahmedabad', 'code': 'APMC001', 'state': 'Gujarat',
             'district': 'Ahmedabad', 'city': 'Ahmedabad', 'phone': '1234567890',
             'email': 'ahmedabad@apmc.in', 'address': 'Market Yard, Ahmedabad'},
            {'name': 'APMC Vadodara', 'code': 'APMC002', 'state': 'Gujarat',
             'district': 'Vadodara', 'city': 'Vadodara', 'phone': '1234567891',
             'email': 'vadodara@apmc.in', 'address': 'Market Yard, Vadodara'},
        ]

        for apmc_data in apmcs:
            APMC.objects.get_or_create(code=apmc_data['code'], defaults=apmc_data)

        # Create Commodities
        commodities = [
            {'name': 'Wheat', 'name_hi': 'गेहूं', 'name_gu': 'ઘઉં', 'category': 'cereals'},
            {'name': 'Rice', 'name_hi': 'चावल', 'name_gu': 'ચોખા', 'category': 'cereals'},
            {'name': 'Cotton', 'name_hi': 'कपास', 'name_gu': 'કપાસ', 'category': 'others'},
        ]

        for com_data in commodities:
            com, _ = Commodity.objects.get_or_create(name=com_data['name'], defaults=com_data)

            # Add varieties
            Variety.objects.get_or_create(
                commodity=com,
                name='Grade A',
                defaults={'grade': 'Premium Quality'}
            )

        # Create Farmer Corner items
        farmer_corners = [
            {
                'title': 'Crop Advisory',
                'icon': 'fa-seedling',
                'description': 'Get expert advice on crop selection and farming practices'
            },
            {
                'title': 'Weather Updates',
                'icon': 'fa-cloud-sun-rain',
                'description': 'Real-time weather forecasts and alerts for your region'
            },
            {
                'title': 'Market Prices',
                'icon': 'fa-truck',
                'description': 'Current market rates for crops in nearby mandis'
            },
            {
                'title': 'Government Schemes',
                'icon': 'fa-hand-holding-heart',
                'description': 'Information about subsidies and farmer welfare schemes'
            },
        ]

        for corner in farmer_corners:
            FarmerCorner.objects.get_or_create(
                title=corner['title'],
                defaults=corner
            )

        self.stdout.write(self.style.SUCCESS('Successfully seeded initial data'))