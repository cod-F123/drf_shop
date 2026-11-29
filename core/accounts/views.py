from django.shortcuts import render
from django.contrib.auth import login
from django.http import HttpResponseBadRequest, JsonResponse
from .models import User, OtpCode

# Create your views here.


def staff_login(request, *args):
    
    if request.method == 'POST':
        
        phone = request.POST.get("phone")
        code = request.POST.get("otp_code")
        
        if not phone or not code:
            return JsonResponse({"error": "phone and otp-code is required !"}, status=400)
            
        
        user = User.objects.filter(phone= phone).first()
        
        if not user or not user.is_staff:
            return JsonResponse({"error" : f"User with {phone} not founded !"}, status=400)
        
        otp_code = OtpCode.objects.select_related("user").filter(user__phone=phone, otp_code=code).first()
        
        if not otp_code:
            return JsonResponse({"error": "Code is incurrect"}, status=400)
        
        if otp_code.is_expired or otp_code.can_try_times < 1:
            return JsonResponse({"error": "Code is Expired"}, status=400)

        login(request, user = user)
        
        return JsonResponse({"details":"login successfuly"}, status=200)
    
    return render(request, "accounts/login.html", {})