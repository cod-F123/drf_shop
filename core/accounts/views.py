from django.shortcuts import render
from django.contrib.auth import login
from django.http import HttpResponseBadRequest, JsonResponse
from .models import User, OtpCode

# Create your views here.


def staff_login(request, *args):
    
    if request.method == 'POST':
        
        login_method = request.POST.get("login_method", "PHONE") # or EMAIL
        code = request.POST.get("otp_code")
        
        if login_method == "EMAIL":
            email = request.POST.get("email")
            
            user = User.objects.filter(email= email).first()
        
        else:
            
            phone = request.POST.get("phone")
            
            user = User.objects.filter(phone= phone).first()
        
        if not code:
            return JsonResponse({"error": "otp-code is required !"}, status=400)
            
        
        if not user or not user.is_staff:
            return JsonResponse({"error" : f"User with {phone} not founded !"}, status=400)
        
        if login_method == "EMAIL":
            otp_code = OtpCode.objects.select_related("user").filter(user__email=email, otp_code=code).first()
        
        else:
            otp_code = OtpCode.objects.select_related("user").filter(user__phone=phone, otp_code=code).first()
        
        if not otp_code:
            return JsonResponse({"error": "Code is incurrect"}, status=400)
        
        if otp_code.is_expired or otp_code.can_try_times < 1:
            return JsonResponse({"error": "Code is Expired"}, status=400)

        login(request, user = user)
        
        return JsonResponse({"details":"login successfuly"}, status=200)
    
    return render(request, "accounts/login.html", {})