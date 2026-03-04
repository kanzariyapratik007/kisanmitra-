from django.shortcuts import redirect
from django.contrib import messages
from functools import wraps

def admin_required(view_func):
    """ફક્ત એડમિન યુઝર માટે જ ઍક્સેસ"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.user_type == 'admin' or request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'આ પેજ ફક્ત એડમિન માટે છે')
                return redirect('core:home')
        else:
            messages.error(request, 'કૃપા કરીને લોગિન કરો')
            return redirect('accounts:login')
    return wrapper

def farmer_required(view_func):
    """ફક્ત ખેડૂત માટે જ ઍક્સેસ"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.user_type == 'farmer':
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'આ પેજ ફક્ત ખેડૂતો માટે છે')
                return redirect('core:home')
        else:
            messages.error(request, 'કૃપા કરીને લોગિન કરો')
            return redirect('accounts:login')
    return wrapper

def buyer_required(view_func):
    """ફક્ત ખરીદદાર માટે જ ઍક્સેસ"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.user_type == 'buyer':
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, 'આ પેજ ફક્ત ખરીદદારો માટે છે')
                return redirect('core:home')
        else:
            messages.error(request, 'કૃપા કરીને લોગિન કરો')
            return redirect('accounts:login')
    return wrapper