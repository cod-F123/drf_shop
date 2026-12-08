from accounts.models import OtpCode
from .Email import send_email

class OTPService:
    
    @staticmethod
    def send_otp(identifier, method, otp_code):
        
        match (method):
            case "email":
                send_email("emails/otp_verification.tpl",{"user_name" : identifier, "otp_code":otp_code},[identifier])
            
            case "phone":
                pass
            
            case _:
                raise ValueError(f"OTP method '{method}' is invalid, method must be 'email' or 'phone'")
    
    @staticmethod
    def verify_otp(identifier, method, code) -> dict:
        
        if method not in ["email", "phone"]:
            raise ValueError(f"OTP method '{method}' is invalid, method must be 'email' or 'phone'")
        
        
        result = {"status":"ok", "error":{}} # or status : bad
        
        if method == "phone":
            otp_code = OtpCode.objects.filter(user__phone = identifier).order_by('-created_at').first()
        
        else:
            otp_code = OtpCode.objects.filter(user__email=identifier).order_by('-created_at').first()
        
        if not otp_code:
            result["status"] = "bad"
            result["error"] = {'otp_code' : 'otp code not found'}
            
            return result
        
        if otp_code.is_expired or otp_code.can_try_times <= 0:
            result["status"] = "bad"
            result["error"] = {'otp_code' : 'code expired'}
            
            return result

        if otp_code.otp_code != code:
            otp_code.can_try_times -= 1
            otp_code.save()
            
            result["status"] = "bad"
            result["error"] = {'otp_code' : 'invalid code'}
            
            return result
        
        otp_code.delete()

        return result