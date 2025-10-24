from django.contrib.auth.models import User
from django.db import connection
from django.db.models import Q
from django.utils import timezone

from django.contrib.auth import authenticate
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken

from rest_framework.permissions import IsAuthenticated
from .serializers import EmailCheckSerializer, RegisterSerializer, LoginSerializer, PropertySerializer, PropertyDetailSerializer, CountrySerializer, SliderSerializer, CompanySerializer, AgentSerializer, BlogSerializer, TestimonialSerializer, PropertyTypeSerializer, AmenitySerializer,OTPVerifySerializer, LoginOTPVerifySerializer,UserProfileSerializer
from django.core.mail import send_mail

from .models import CustomUser, UserProperty, Country, Slider, RealEstateCompany, Agent, Blogs, Testimonial, PropertyType, Amenity,regesteruser,UserPaymentPlan,PropertyImage
from django.shortcuts import get_object_or_404
from django.contrib.admin import ModelAdmin
from rest_framework.generics import ListAPIView
from .utils import get_logged_in_user


class EmailCheckView(APIView):
    def post(self, request):
        serializer = EmailCheckSerializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            
            if CustomUser.objects.filter(email=email).exists():
                # User already exists
                return Response(
                    {"message": "User exists, please enter password", "email": email, "status": "login"},
                    status=status.HTTP_200_OK
                )
            else:
                # New user
                return Response(
                    {"message": "New user, please create password", "email": email, "status": "register"},
                    status=status.HTTP_200_OK
                )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# -----------------------
# Registration & OTP
# -----------------------
class RegisterView(APIView):
    def post(self, request):
        phone = request.data.get('phone')
        if regesteruser.objects.filter(phone=phone).exists():
            return Response({"error": "Phone number already registered"}, status=status.HTTP_400_BAD_REQUEST)

        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "OTP sent to your phone"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class OTPVerifyView(APIView):
    def post(self, request):
        serializer = OTPVerifySerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            # set session after registration
            request.session['user_id'] = user.id
            request.session.modified = True
            return Response({"message": "User registered successfully", "user_id": user.id}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# -----------------------
# Login & OTP Verify
# -----------------------
class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Login OTP sent to your phone"}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginOTPVerifyView(APIView):
    def post(self, request):
        serializer = LoginOTPVerifySerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()  # this returns the regesteruser instance
            request.session['user_id'] = user.id
            request.session.modified = True
            return Response({"message": "Login successful", "user_id": user.id}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    def post(self, request):
        request.session.flush()
        return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)


# -----------------------
# Property CRUD
# -----------------------
class PropertyCreateView(APIView):
    def post(self, request):
       
        serializer = PropertySerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            property_obj = serializer.save()

            # Handle optional images
            images = request.FILES.getlist('images') if 'images' in request.FILES else []
            for img in images:
                PropertyImage.objects.create(property=property_obj, image=img)

            # Handle optional payment plans
            plan_names = request.data.getlist('payment_name[]') if 'payment_name[]' in request.data else []
            plan_amounts = request.data.getlist('payment_amount[]') if 'payment_amount[]' in request.data else []
            for name, amount in zip(plan_names, plan_amounts):
                if name and amount:
                    UserPaymentPlan.objects.create(property=property_obj, payment_name=name, payment_amount=amount)

            return Response({"message": "Property added successfully", "property_id": property_obj.id}, status=201)
        return Response(serializer.errors, status=400)


class PropertyUpdateView(APIView):
    def put(self, request, pk):
     
        property_obj = get_object_or_404(UserProperty, pk=pk)
        serializer = PropertySerializer(property_obj, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            property_obj = serializer.save()

            # Optional images
            images = request.FILES.getlist('images') if 'images' in request.FILES else []
            for img in images:
                PropertyImage.objects.create(property=property_obj, image=img)

            # Optional payment plans
            plan_names = request.data.getlist('payment_name[]') if 'payment_name[]' in request.data else []
            plan_amounts = request.data.getlist('payment_amount[]') if 'payment_amount[]' in request.data else []
            if plan_names and plan_amounts:
                UserPaymentPlan.objects.filter(property=property_obj).delete()
                for name, amount in zip(plan_names, plan_amounts):
                    if name and amount:
                        UserPaymentPlan.objects.create(property=property_obj, payment_name=name, payment_amount=amount)

            return Response({"message": "Property updated successfully", "property_id": property_obj.id}, status=200)
        return Response(serializer.errors, status=400)


class PropertyListView(APIView):
    def get(self, request,user):
       

        properties = UserProperty.objects.filter(user=user)
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=200)


class PropertyDeleteView(APIView):
    def delete(self, request, pk):
        
       
        property_obj = get_object_or_404(UserProperty, pk=pk)
        property_obj.delete()
        return Response({"message": "Property deleted successfully"}, status=200)



# -----------------------
# User Profile (GET & UPDATE)
# -----------------------
class UserProfileView(APIView):
  
    def get(self, request,pk):
       

        serializer = UserProfileSerializer(pk)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request,pk):
       

        serializer = UserProfileSerializer(
            pk, 
            data=request.data, 
            partial=True, 
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "Profile updated successfully",
                "data": serializer.data
            }, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PropertyStepView(APIView):
    def post(self, request, step):
        data = request.data.copy()
        data["user"] = request.user.id  

        # Agar naye property create karna hai
        if step == "basic":
            serializer = PropertySerializer(data=data)
            if serializer.is_valid():
                property_obj = serializer.save()
                return Response({"message": "Step 1 completed", "property_id": property_obj.id}, status=201)
            return Response(serializer.errors, status=400)

        # Agar existing property ko update karna hai
        property_id = request.data.get("property_id")
        if not property_id:
            return Response({"error": "property_id required"}, status=400)

        try:
            property_obj = UserProperty.objects.get(id=property_id, user=request.user)
        except UserProperty.DoesNotExist:
            return Response({"error": "Property not found"}, status=404)

        serializer = PropertySerializer(property_obj, data=data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({"message": f"Step {step} saved", "property_id": property_id}, status=200)
        return Response(serializer.errors, status=400)


# # Get Property Details
# class PropertyDetailView(APIView):
#     def get(self, request, pk):
#         try:
#             property_obj = UserProperty.objects.get(pk=pk)
#         except Property.DoesNotExist:
#             return Response({"error": "Property not found"}, status=404)

#         serializer = PropertySerializer(property_obj)
#         return Response(serializer.data, status=200)
    



class PropertyFullDetailView(APIView):
    def get(self, request, pk):
        try:
            property_obj = UserProperty.objects.filter(
                pk=pk,
                status=1
            ).filter(
                Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
            ).first()
            
            if not property_obj:
                raise UserProperty.DoesNotExist
                
        except UserProperty.DoesNotExist:
            return Response({"error": "Property not found"}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = PropertyDetailSerializer(property_obj)
        return Response(serializer.data, status=status.HTTP_200_OK)

class AllPropertiesView(APIView):
    def get(self, request):
        properties = UserProperty.objects.filter(
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyByCountryView(APIView):
    def get(self, request, country_id):
        properties = UserProperty.objects.filter(
            country_id=country_id,
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyByTypeView(APIView):
    def get(self, request, looking_to):
        properties = UserProperty.objects.filter(
            looking_to=looking_to,
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
   
class PropertyByPropertyTypeView(APIView):
    def get(self, request, property_type_id):
        properties = UserProperty.objects.filter(
            property_type_id=property_type_id,
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyByCommercialView(APIView):
    def get(self, request):
        properties = UserProperty.objects.filter(
            status=1
        ).filter(
            Q(looking_to=3) | Q(looking_to=4)
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyByAgentView(APIView):
    def get(self, request, agent_id):
        properties = UserProperty.objects.filter(
            agent_id=agent_id,
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class PropertyByCompanyView(APIView):
    def get(self, request, company_id):
        properties = UserProperty.objects.filter(
            company_id=company_id,
            status=1
        ).filter(
            Q(expire_at__isnull=True) | Q(expire_at__gte=timezone.now())
        )
        serializer = PropertySerializer(properties, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
# ✅ All Countries
class CountryListView(APIView):
    def get(self, request):
        countries = Country.objects.all()
        serializer = CountrySerializer(countries, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

# ✅ All Sliders
class SliderListView(APIView):
    def get(self, request):
        sliders = Slider.objects.all()
        serializer = SliderSerializer(sliders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    # ✅ All Agents
class AgentListView(APIView):
    def get(self, request):
        agents = Agent.objects.all()
        serializer = AgentSerializer(agents, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class CompanyListView(APIView):
    def get(self, request):
        companies = RealEstateCompany.objects.all()
        serializer = CompanySerializer(companies, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class CompanyById(APIView):
    def get(self, request, company_id):
        company = RealEstateCompany.objects.filter(id=company_id)
        serializer = CompanySerializer(company, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class PropertyTypeById(APIView):
    def get(self, request, property_type_id):
        property_type = PropertyType.objects.filter(id=property_type_id)
        serializer = PropertyTypeSerializer(property_type, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
class PropertyTypeByLookingTo(APIView):
    def get(self, request, looking_to):
        property_type = PropertyType.objects.filter(looking_to=looking_to)
        serializer = PropertyTypeSerializer(property_type, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
class CountryById(APIView):
    def get(self, request, country_id):
        country = Country.objects.filter(id=country_id)
        serializer = CountrySerializer(country, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class AmenityById(APIView):
    def get(self, request, amenity_id):
        amenity = Amenity.objects.filter(id=amenity_id)
        serializer = AmenitySerializer(amenity, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
class PropertyAmenityList(APIView):
    def get(self, request, property_id):
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, property_id, amenity_id FROM pro_property_amenities where property_id=%s", [property_id])
            rows = cursor.fetchall()
            
            # Convert to list of dicts
            data = [
                {"id": row[0], "property_id": row[1], "amenity_id": row[2]}
                for row in rows
            ]
        return Response(data)
class BlogListView(APIView):
    def get(self, request):
        blogs = Blogs.objects.all()
        serializer = BlogSerializer(blogs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class TestimonialListView(APIView):
    def get(self, request):
        testimonials = Testimonial.objects.all()
        serializer = TestimonialSerializer(testimonials, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK) 
   