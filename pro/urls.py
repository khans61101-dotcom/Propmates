from django.urls import path
from .views import EmailCheckView, RegisterView, LoginView, PropertyStepView, PropertyFullDetailView, AllPropertiesView, PropertyByCountryView, PropertyByTypeView, CountryListView, SliderListView, AgentListView, CompanyListView, PropertyByAgentView, PropertyByCompanyView, BlogListView, TestimonialListView, CompanyById, PropertyTypeById, CountryById, AmenityById, PropertyAmenityList,PropertyByCommercialView,OTPVerifyView,LoginOTPVerifyView,PropertyCreateView,PropertyUpdateView,PropertyListView,PropertyDeleteView,UserProfileView,PropertyByPropertyTypeView,PropertyTypeByLookingTo
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    
    path('check-email/', EmailCheckView.as_view(), name='check-email'),
    path('register/', RegisterView.as_view(), name='register'),
    path('verify-otp/', OTPVerifyView.as_view(), name='verify-otp'),
    path('login/', LoginView.as_view(), name='login'),
    path('verify-login-otp/', LoginOTPVerifyView.as_view(), name='verify-login-otp'),
    # path('profile/', ProfileView.as_view(), name='profile'),
    path("property/<str:step>/", PropertyStepView.as_view(), name="property-step"),
    path("property-create/", PropertyCreateView.as_view(), name="property-create"),
  
    path("property-update/<int:pk>/", PropertyUpdateView.as_view(), name="property-update"),
    path("property-list/<int:user>/", PropertyListView.as_view(), name="property-list"),
    path("property-delete/<int:pk>/", PropertyDeleteView.as_view(), name="property-delete"),
    path('user-profile/', UserProfileView.as_view(), name='user-profile'),
    # path("property/detail/<int:pk>/", PropertyDetailView.as_view(), name="property-detail"),
    path("property/full/<int:pk>/", PropertyFullDetailView.as_view(), name="property-full"),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('properties/', AllPropertiesView.as_view(), name='all-properties'),
    path('properties/', AllPropertiesView.as_view(), name='all-properties'),
    path('properties/commercial/', PropertyByCommercialView.as_view(), name='properties-by-commercial'),
    path('properties/country/<int:country_id>/', PropertyByCountryView.as_view(), name='properties-by-country'),
    path('properties/type/<int:looking_to>/', PropertyByTypeView.as_view(), name='properties-by-type'),
    path('properties/propertytype/<int:property_type_id>/', PropertyByPropertyTypeView.as_view(), name='properties-by-propertytype'),

    path('properties/agent/<int:agent_id>/', PropertyByAgentView.as_view(), name='properties-by-agent'),
    path('properties/company/<int:company_id>/', PropertyByCompanyView.as_view(), name='properties-by-company'),
    path('countries/', CountryListView.as_view(), name='all-countries'),
    path('company/<int:company_id>/', CompanyById.as_view(), name='company-by-id'),
    path('propertytype/<int:property_type_id>/', PropertyTypeById.as_view(), name='property-type-by-id'),
    path('propertytype/looking_to/<int:looking_to>/', PropertyTypeByLookingTo.as_view(), name='property-type-by-looking-to'),
    path('country/<int:country_id>/', CountryById.as_view(), name='country-by-id'),
    path('amenity/<int:amenity_id>/', AmenityById.as_view(), name='amenity-by-id'),
    path('propertyamenity/<int:property_id>/', PropertyAmenityList.as_view(), name='property-amenity-by-id'),

    path('sliders/', SliderListView.as_view(), name='all-sliders'),
    path('agents/', AgentListView.as_view(), name='all-agents'),
    path('companies/', CompanyListView.as_view(), name='all-companies'),
    path('blogs/', BlogListView.as_view(), name='all-blogs'),
    path('testimonials/', TestimonialListView.as_view(), name='all-testimonials'),



]