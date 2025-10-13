from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    CustomUser,
    UserProperty,
    Country,
    Slider,
    RealEstateCompany,
    Agent,
    Blogs,
    Testimonial,
    regesteruser,
    PropertyType,
    Amenity,
    UserPaymentPlan

    

  
)

from .utils import generate_otp,verify_otp

class EmailCheckSerializer(serializers.Serializer):
    email = serializers.EmailField()



class RegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = regesteruser
        fields = ['user_type', 'phone', 'country']

    def create(self, validated_data):
        otp = generate_otp(validated_data['phone'])
        # send OTP via SMS here (e.g., Twilio)
        print("Generated OTP:", otp)  # debug
        return validated_data


class OTPVerifySerializer(serializers.Serializer):
    phone = serializers.CharField()
    otp = serializers.CharField()
    user_type = serializers.CharField()
    country = serializers.CharField()

    def validate(self, data):
        if not verify_otp(data['phone'], data['otp']):
            raise serializers.ValidationError("Invalid or expired OTP")
        return data

    def create(self, validated_data):
        user = regesteruser.objects.create(
            user_type=validated_data['user_type'],
            phone=validated_data['phone'],
            country=validated_data['country'],
            property_limit="3",
            
            is_verified=True
        )
        return user


class LoginSerializer(serializers.Serializer):
    phone = serializers.CharField()

    def validate(self, data):
        phone = data.get('phone')
        if not regesteruser.objects.filter(phone=phone, is_verified=True).exists():
            raise serializers.ValidationError("User not found or not verified")
        return data

    def create(self, validated_data):
        otp = generate_otp(validated_data['phone'])
        print("Login OTP:", otp)
        return validated_data


class LoginOTPVerifySerializer(serializers.Serializer):
    phone = serializers.CharField()
    otp = serializers.CharField()

    def validate(self, data):
        phone = data.get('phone')
        otp = data.get('otp')

        if not regesteruser.objects.filter(phone=phone, is_verified=True).exists():
            raise serializers.ValidationError("User not found or not verified")

        if not verify_otp(phone, otp):
            raise serializers.ValidationError("Invalid or expired OTP")

        return data

    def create(self, validated_data):
        user = regesteruser.objects.get(phone=validated_data['phone'])
        return user  # return user object directly for session/auth
        

from .utils import get_logged_in_user

class PropertySerializer(serializers.ModelSerializer):
    amenities = serializers.PrimaryKeyRelatedField(
        queryset=Amenity.objects.all(), many=True, required=False
    )

    class Meta:
        model = UserProperty
        fields = "__all__"
        read_only_fields = ['user', 'created_at', 'updated_at']

    def create(self, validated_data):
        request = self.context.get('request')
        user_id = request.data.get('user_id')

    

        if not user_id:
         raise serializers.ValidationError({"user_id": "This field is required."})

        try:
            user = regesteruser.objects.get(id=user_id)
        except regesteruser.DoesNotExist:
            raise serializers.ValidationError({"user_id": "Invalid user id."})
        # Extract amenitie
        amenities = validated_data.pop('amenities', [])

        # Create the property with correct user instance
        property_instance = UserProperty.objects.create(user=user, **validated_data)

        # Assign amenities
        if amenities:
            property_instance.amenities.set(amenities)

        # Handle files
        for field in ['video', 'brochure', 'image2', 'image3']:
            if request.FILES.get(field):
                setattr(property_instance, field, request.FILES[field])
        property_instance.save()
        return property_instance

    def update(self, instance, validated_data):
        amenities = validated_data.pop('amenities', None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if amenities is not None:
            instance.amenities.set(amenities)
        return instance


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = regesteruser
        fields = [
            "name", "email", "phone", "address", "country", "state", "city", "pincode",
            "image", "company_register_no", "cp_name", "cp_email", "cp_phone", "cp_designation"
        ]
        read_only_fields = ["phone"]

    def update(self, instance, validated_data):
        request = self.context.get('request')
        if request.FILES.get('image'):
            instance.image = request.FILES['image']

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class PropertyDetailSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProperty
        fields = "__all__"
class PropertyTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = PropertyType
        fields = "__all__"

class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = "__all__"

class SliderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Slider
        fields = "__all__"
class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = RealEstateCompany
        fields = "__all__"
        
class AgentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Agent
        fields = "__all__"

class AmenitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Amenity
        fields = "__all__"



class BlogSerializer(serializers.ModelSerializer):
    class Meta:
        model = Blogs
        fields = "__all__"
class TestimonialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Testimonial
        fields = "__all__"