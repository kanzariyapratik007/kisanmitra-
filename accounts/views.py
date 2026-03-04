from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext as _
from .forms import UserRegistrationForm, UserLoginForm, FarmerProfileForm, BuyerProfileForm
from .models import FarmerProfile, BuyerProfile
from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib import messages
from .models import User, FarmerProfile, BuyerProfile
from .decorators import admin_required, farmer_required, buyer_required
def register_view(request):
    if request.method == 'POST':
        # ફોર્મ ડેટા મેળવો
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone_number = request.POST.get('phone_number')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        user_type = request.POST.get('user_type')  # 'farmer' અથવા 'buyer'

        # પાસવર્ડ ચેક કરો
        if password1 != password2:
            messages.error(request, 'પાસવર્ડ મેળ ખાતા નથી')
            return redirect('accounts:register')

        # યુઝર બનાવો (ક્યારેય admin ન બનાવી શકે)
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            phone_number=phone_number,
            user_type=user_type
        )

        # પ્રોફાઇલ બનાવો
        if user_type == 'farmer':
            FarmerProfile.objects.create(
                user=user,
                land_size=request.POST.get('land_size'),
                primary_crops=request.POST.get('primary_crops'),
                aadhar_number=request.POST.get('aadhar_number'),
                bank_account=request.POST.get('bank_account'),
                ifsc_code=request.POST.get('ifsc_code')
            )
            messages.success(request, 'ખેડૂત તરીકે રજિસ્ટ્રેશન સફળ!')
        elif user_type == 'buyer':
            BuyerProfile.objects.create(
                user=user,
                company_name=request.POST.get('company_name'),
                gst_number=request.POST.get('gst_number'),
                license_number=request.POST.get('license_number')
            )
            messages.success(request, 'ખરીદદાર તરીકે રજિસ્ટ્રેશન સફળ!')
        else:
            messages.error(request, 'અમાન્ય યુઝર પ્રકાર')
            user.delete()
            return redirect('accounts:register')

        # લોગિન કરાવો
        login(request, user)
        return redirect('core:home')

    return render(request, 'accounts/register.html')

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, _('Successfully logged in!'))
                return redirect('core:home')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, _('Successfully logged out!'))
    return redirect('core:home')

@login_required
def profile_view(request):
    """યુઝરની પ્રોફાઇલ જુઓ અને અપડેટ કરો"""

    if request.method == 'POST':
        # ડીબગ માટે - જુઓ કે POST ડેટા આવે છે કે નહીં
        print("POST ડેટા:", request.POST)
        print("FILES:", request.FILES)

        # બેઝિક યુઝર માહિતી અપડેટ કરો
        user = request.user
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.phone_number = request.POST.get('phone_number', user.phone_number)
        user.village = request.POST.get('village', user.village)
        user.district = request.POST.get('district', user.district)
        user.state = request.POST.get('state', user.state)
        user.address = request.POST.get('address', user.address)

        # પ્રોફાઇલ ફોટો અપલોડ
        if 'profile_picture' in request.FILES:
            user.profile_picture = request.FILES['profile_picture']
            print("ફોટો અપલોડ થયો:", request.FILES['profile_picture'])

        user.save()  # યુઝર સેવ કરો
        print("યુઝર સેવ થયો:", user.username)

        # ખેડૂત પ્રોફાઇલ અપડેટ કરો
        if hasattr(request.user, 'farmer_profile'):
            profile = request.user.farmer_profile
            profile.land_size = request.POST.get('land_size') or profile.land_size
            profile.primary_crops = request.POST.get('primary_crops', profile.primary_crops)
            profile.aadhar_number = request.POST.get('aadhar_number', profile.aadhar_number)
            profile.bank_account = request.POST.get('bank_account', profile.bank_account)
            profile.ifsc_code = request.POST.get('ifsc_code', profile.ifsc_code)
            profile.save()
            print("ખેડૂત પ્રોફાઇલ સેવ થઈ")

        # ખરીદદાર પ્રોફાઇલ અપડેટ કરો
        elif hasattr(request.user, 'buyer_profile'):
            profile = request.user.buyer_profile
            profile.company_name = request.POST.get('company_name', profile.company_name)
            profile.gst_number = request.POST.get('gst_number', profile.gst_number)
            profile.license_number = request.POST.get('license_number', profile.license_number)
            profile.save()
            print("ખરીદદાર પ્રોફાઇલ સેવ થઈ")

        messages.success(request, 'પ્રોફાઇલ સફળતાપૂર્વક અપડેટ થઈ!')
        return redirect('accounts:profile')

    # GET રિક્વેસ્ટ માટે - ફોર્મ બતાવો
    return render(request, 'accounts/profile.html')


from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm

@login_required
def change_password(request):
    """પાસવર્ડ બદલો"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # મહત્વનું!
            messages.success(request, 'તમારો પાસવર્ડ સફળતાપૂર્વક બદલાઈ ગયો!')
            return redirect('accounts:profile')
        else:
            messages.error(request, 'કૃપા કરીને નીચેની ભૂલો સુધારો.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
def logout_all(request):
    """બધા ઉપકરણોમાંથી લોગઆઉટ"""
    # Django ના session મોડલનો ઉપયોગ કરીને બધા સેશન ડિલીટ કરો
    from django.contrib.sessions.models import Session
    for session in Session.objects.all():
        if session.get_decoded().get('_auth_user_id') == str(request.user.id):
            session.delete()

    logout(request)
    messages.success(request, 'બધા ઉપકરણોમાંથી લોગઆઉટ થઈ ગયા!')
    return redirect('core:home')

@login_required
def delete_account(request):
    """એકાઉન્ટ ડિલીટ કરો"""
    if request.method == 'POST':
        user = request.user
        logout(request)
        user.delete()
        messages.success(request, 'તમારું એકાઉન્ટ ડિલીટ કરી દેવામાં આવ્યું છે. આવશ્યકતા હોય તો ફરી રજિસ્ટર કરો.')
        return redirect('core:home')

    return render(request, 'accounts/confirm_delete.html')