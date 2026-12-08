from rest_framework import serializers
from accounts.models import User, OtpCode, Profile, AddressUser
from accounts.services.OTP import OTPService

class SendVerifyCodeSerializer(serializers.ModelSerializer):
    otp_code = serializers.CharField(read_only=True)
    phone = serializers.CharField(max_length=13, min_length=11, required=False, write_only=True)
    email = serializers.EmailField(required=False, write_only=True)

    def validate(self, attrs):

        phone = attrs.get("phone")
        email = attrs.get("email")
        
        if not phone and not email:
            raise serializers.ValidationError({"error":"phone or email required"})
        
        if phone:

            if not phone.isdigit() or len(phone) < 11 or not phone.startswith(("98","09")):
                raise serializers.ValidationError({"phone" : "Invalid phone format"})
            
            attrs["method"] = "phone"
            user , created = User.objects.get_or_create(phone = phone)
        
        else:
            attrs["method"] = "email"
            user, created = User.objects.get_or_create(email=email)

        if not created:
            last_otp = OtpCode.objects.filter(user = user).order_by('-created_at').first()

            if last_otp and not last_otp.is_expired:
                raise serializers.ValidationError({'error' : 'otp before sended'})
        
        attrs['user'] = user 
            

        return super().validate(attrs)

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        rep.pop('otp_code')

        rep['msg'] = 'code sended'

        return rep

    def create(self, validated_data):
        otp_code = OtpCode.objects.create(user = validated_data['user'])
        
        identifier = validated_data.get("phone") if validated_data.get("method") == "phone" else validated_data.get("email")
        OTPService.send_otp(identifier, method=validated_data.get("method"), otp_code=otp_code.otp_code)
        
        return otp_code
    
    class Meta:
        model = OtpCode
        fields  = ['otp_code', 'phone', 'email']
        

class VerifyCodeSerializer(serializers.Serializer):
    otp_code = serializers.CharField()
    phone = serializers.CharField(max_length=13, min_length=11, required=False, write_only=True)
    email = serializers.EmailField(required=False, write_only=True)

    def validate(self, attrs):
        
        phone = attrs.get("phone")
        email = attrs.get("email")
        code = attrs.get("otp_code")
        
        if not phone and not email:
            raise serializers.ValidationError({"error":"phone or email required"})

        identifier, method= (phone, "phone") if phone else (email, "email")
        
        attrs["method"] = method
        
        result = OTPService.verify_otp(identifier, method=method, code=code)
        
        if result.get("status") != "ok":
            raise serializers.ValidationError(result.get("error"))


        return super().validate(attrs)

    class Meta:
        fields = ['otp_code', 'phone', 'email']
        writeonly_fields = ['otp_code', 'phone', 'email']


class UserInfoSerailzier(serializers.ModelSerializer):
    full_name = serializers.CharField(required = False, allow_blank=True)

    def update(self, instance, validated_data):

        if 'full_name' in validated_data:
            user_profile = Profile.objects.select_related("user").get(
                user=self.context["request"].user
            )

            user_profile.full_name = validated_data.pop('full_name')
            user_profile.save(update_fields=['full_name'])

        return super().update(instance, validated_data)

    def to_representation(self, instance):
        rep = super().to_representation(instance)

        rep['full_name'] = self.context['request'].user.profile.full_name

        return rep

    class Meta:
        model = User 
        fields = ['id','email', 'full_name']
        read_only_fields = ['id']


class AddressUserSerializer(serializers.ModelSerializer):

    def create(self, validated_data):
        validated_data['user'] = self.context["request"].user 
        
        return super().create(validated_data)

    class Meta:
        model = AddressUser
        fields = ['id', 'title', 'address', 'zip_code']
        read_only_fields = ['id']