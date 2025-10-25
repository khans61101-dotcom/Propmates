from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.db.models import OuterRef, Subquery
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime
import datetime


from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.db import models
from .models import CustomUser, UserProperty, Country, Slider, RealEstateCompany, Agent, Blogs, Testimonial, PropertyType, Amenity, UserPaymentPlan,UserPropertyImage,regesteruser,Contactquery

def admin_login(request):
    if request.method == "POST":
        email = request.POST.get('email')   # form me 'username' ko 'email' se match karein
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)
        if user is not None:
            if user.is_staff:  # sirf admin ya staff login kar sake
                login(request, user)
                return redirect('dashboard_home')  # dashboard ka home page
            else:
                messages.error(request, "You are not authorized!")
        else:
            messages.error(request, "Invalid email or password!")

    return render(request, "dashboard/login.html")

def dashboard_home(request):
    today = datetime.date.today()  # YYYY-MM-DD

    # Filter users created today
    today_users = regesteruser.objects.filter(created_at=today).order_by('-id')

    user_name_subquery = regesteruser.objects.filter(id=OuterRef('user')).values('name')[:1]

    property_list = UserProperty.objects.filter(created_at=today).annotate(user_name=Subquery(user_name_subquery)).exclude(user=0).order_by('-id')

    totals = {
        'contact_queries': Contactquery.objects.count(),
        'properties': UserProperty.objects.filter(status=1).count(),
        'users': regesteruser.objects.count(),
        'agents': Agent.objects.count(),
        'amenities': Amenity.objects.count(),
        'blogs': Blogs.objects.count(),
        'testimonials': Testimonial.objects.count(),
        'sliders': Slider.objects.count(),
        'companies': RealEstateCompany.objects.count(),
        'buy_property': UserProperty.objects.filter(looking_to=1).count(),
        'rent_property': UserProperty.objects.filter(looking_to=2).count(),
        'new_property': UserProperty.objects.filter(looking_to=5).count(),


        
    }

    return render(request, "dashboard/dashboard.html", {'totals': totals,'todayuser':today_users,"property": property_list})


@login_required
def Profile(request):
    user = request.user  # logged-in user

    if request.method == "POST":
        if "update_profile" in request.POST:
            name = request.POST.get("full_name")
            email = request.POST.get("email")
            phone = request.POST.get("phone")

            user.full_name = name
            user.email = email
            user.phone = phone
            user.save()

            messages.success(request, "✅ Profile updated successfully!")

        elif "change_password" in request.POST:
            current_password = request.POST.get("current_password")
            new_password = request.POST.get("new_password")
            confirm_password = request.POST.get("confirm_password")

            if not user.check_password(current_password):
                messages.error(request, "❌ Current password is incorrect.")
            elif new_password != confirm_password:
                messages.error(request, "❌ New passwords do not match.")
            else:
                user.set_password(new_password)
                user.save()
                update_session_auth_hash(request, user)  # keeps user logged in
                messages.success(request, "🔒 Password changed successfully!")

        return redirect("profile")  # reload page after post

    return render(request, "dashboard/profile.html", {"row": user})

def addteam(request):
    

    if request.method == "POST":
        # Copy POST data to a dictionary, keep only model fields
        from_data = request.POST.dict()  # converts QueryDict to regular dict

        ignore_keys = ['csrfmiddlewaretoken', 'imageUpload']
        for key in ignore_keys:
          from_data.pop(key, None)

        # Handle image file
        image = request.FILES.get('imageUpload')
        if image:
            from_data['image'] = image

         # Create agent directly with all matching fields
        Agent.objects.create(**from_data)
        messages.success(request, f"Team member '{from_data.get('name')}' added successfully!")
        return redirect("view_member")

    return render(request, "dashboard/ourteam.html")


def editMember(request, pk):
    member = get_object_or_404(Agent, pk=pk)

    if request.method == "POST":
        # Convert POST data to a dict
        from_data = request.POST.dict()

        # Remove keys that are not model fields
        ignore_keys = ['csrfmiddlewaretoken', 'imageUpload']
        for key in ignore_keys:
            from_data.pop(key, None)

        # Update all fields dynamically
        for key, value in from_data.items():
            setattr(member, key, value)

        # Handle new image if uploaded
        image = request.FILES.get('imageUpload')
        if image:
            member.image = image

        member.save()
        messages.success(request, f"Member '{member.name}' updated successfully!")
        return redirect("view_member")  # ✅ redirect to member list

    context = {"member": member}
    return render(request, "dashboard/ourteam.html", context)
def viewTeam(request):
    agents = Agent.objects.all().order_by('-id')
    return render(request, "dashboard/view_team.html", {"agents": agents})

def deleteMember(request, pk):
    agent = get_object_or_404(Agent, pk=pk)
    agent.delete()
    messages.success(request, f"Member '{agent.name}' deleted successfully!")
    return redirect("view_member")



def addCountry(request, pk=None):
  
    if pk:
        row = get_object_or_404(Country, pk=pk)
    else:
        row = None

    if request.method == "POST":
        from_data = request.POST.dict()  # convert QueryDict to dict

        # Remove csrf token
        from_data.pop('csrfmiddlewaretoken', None)

        if row:  # Edit
            for key, value in from_data.items():
                setattr(row, key, value)
            row.save()
            messages.success(request, f"Country '{row.name}' updated successfully!")
        else:  # Add
            Country.objects.create(**from_data)
            messages.success(request, f"Country '{from_data.get('name')}' added successfully!")

        return redirect("view_country")

    context = {"row": row}
    return render(request, "dashboard/country.html", context)



def viewCountry(request):
    country = Country.objects.all().order_by('-id')  
    return render(request, "dashboard/view_country.html", {"country": country})

def deleteCountry(request, pk):
    country = get_object_or_404(Country, pk=pk)
    country.delete()
    messages.success(request, f"Country deleted successfully!")
    return redirect("view_country")

def addPropertyType(request, pk=None):
    # Fetch row if editing
    if pk:
        row = get_object_or_404(PropertyType, pk=pk)
    else:
        row = None

    # Define categories for dropdown
    categories = [
        (1, 'Buy'),
        (2, 'Rent'),
        (3, 'Commercial Buy'),
        (4, 'Commercial Rent'),
        (5, 'New Project')
    ]

    if request.method == "POST":
        from_data = request.POST.dict()  # convert QueryDict to dict
        from_data.pop('csrfmiddlewaretoken', None)

        if row:  # Edit
            for key, value in from_data.items():
                setattr(row, key, value)
            row.save()
            messages.success(request, f"Property Type '{row.name}' updated successfully!")
        else:  # Add
            PropertyType.objects.create(**from_data)
            messages.success(request, f"Property Type '{from_data.get('name')}' added successfully!")

        return redirect("view_propertytype")

    context = {
        "row": row,
        "categories": categories,  # pass categories to template
    }
    return render(request, "dashboard/propertytype.html", context)

def viewPropertyType(request):
    property_types = PropertyType.objects.all().order_by('-id')  # descending by id
    return render(request, "dashboard/view_propertytype.html", {"PropertyType": property_types})
def deletePropertyType(request, pk):
    property_type = get_object_or_404(PropertyType, pk=pk)  # fetch instance
    property_type.delete()  # delete the instance
    messages.success(request, "Property Type deleted successfully!")
    return redirect("view_propertytype")
def addAmenity(request, pk=None):
  
    if pk:
        row = get_object_or_404(Amenity, pk=pk)
    else:
        row = None

    if request.method == "POST":
        from_data = request.POST.dict()  # convert QueryDict to dict

        # Remove csrf token
        from_data.pop('csrfmiddlewaretoken', None)

        if row:  # Edit
            for key, value in from_data.items():
                setattr(row, key, value)
            row.save()
            messages.success(request, f"Amenity '{row.name}' updated successfully!")
        else:  # Add
            Amenity.objects.create(**from_data)
            messages.success(request, f"Amenity '{from_data.get('name')}' added successfully!")

        return redirect("view_amenity")

    context = {"row": row}
    return render(request, "dashboard/amenities.html", context)



def viewAmenity(request):
    Amenities = Amenity.objects.all().order_by('-id')  
    return render(request, "dashboard/view_amenities.html", {"amenity": Amenities})

def deleteAmenity(request, pk):
    Amenities = get_object_or_404(Amenity, pk=pk)
    Amenities.delete()
    messages.success(request, f"Amenity deleted successfully!")
    return redirect("view_amenity")
def addCompany(request, pk=None):
    if pk:
        company = get_object_or_404(RealEstateCompany, pk=pk)
    else:
        company = None

    if request.method == "POST":
        # Convert POST data to dict
        form_data = request.POST.dict()
        form_data.pop('csrfmiddlewaretoken', None)  # Remove CSRF token

        # Handle image upload
        image = request.FILES.get('imageUpload')
        if image:
            form_data['image'] = image

        if company:  # Edit
            for key, value in form_data.items():
                setattr(company, key, value)
            company.save()
            messages.success(request, f"Company '{company.name}' updated successfully!")
        else:  # Add
            RealEstateCompany.objects.create(**form_data)
            messages.success(request, f"Company '{form_data.get('name')}' added successfully!")

        return redirect("view_company")

    context = {"row": company}
    return render(request, "dashboard/add_company.html", context)

def viewCompany(request):
    company = RealEstateCompany.objects.all().order_by('-id')  
    return render(request, "dashboard/view_company.html", {"company": company})

def deleteCompany(request, pk):
    company = get_object_or_404(RealEstateCompany, pk=pk)
    company.delete()
    messages.success(request, f"Company deleted successfully!")
    return redirect("view_company")

def addSlider(request, pk=None):
    if pk:
        slider = get_object_or_404(Slider, pk=pk)
    else:
        slider = None

    if request.method == "POST":
        # Convert POST data to dict
        form_data = request.POST.dict()
        form_data.pop('csrfmiddlewaretoken', None)  # Remove CSRF token

        # Handle image upload
        image = request.FILES.get('imageUpload')
        if image:
            form_data['image'] = image

        if slider:  # Edit
            for key, value in form_data.items():
                setattr(slider, key, value)
            slider.save()
            messages.success(request, f"slider '{slider.title}' updated successfully!")
        else:  # Add
            Slider.objects.create(**form_data)
            messages.success(request, f"slider '{form_data.get('title')}' added successfully!")

        return redirect("view_slider")

    context = {"row": slider}
    return render(request, "dashboard/slider.html", context)

def viewSlider(request):
    slider = Slider.objects.all().order_by('-id')  
    return render(request, "dashboard/view_slider.html", {"slider": slider})

def deleteSlider(request, pk):
    slider = get_object_or_404(Slider, pk=pk)
    slider.delete()
    messages.success(request, f"slider deleted successfully!")
    return redirect("view_slider")
def addBlog(request, pk=None):
    if pk:
        blog = get_object_or_404(Blogs, pk=pk)
    else:
        blog = None

    if request.method == "POST":
        # Convert POST data to dict
        form_data = request.POST.dict()
        form_data.pop('csrfmiddlewaretoken', None)  # Remove CSRF token

        # Handle image upload
        image = request.FILES.get('imageUpload')
        if image:
            form_data['image'] = image

        if blog:  # Edit
            for key, value in form_data.items():
                setattr(blog, key, value)
            blog.save()
            messages.success(request, f"Blog '{blog.title}' updated successfully!")
        else:  # Add
            Blogs.objects.create(**form_data)
            messages.success(request, f"Blog '{form_data.get('title')}' added successfully!")

        return redirect("view_blog")

    context = {"row": blog}
    return render(request, "dashboard/blog.html", context)

def viewBlog(request):
    blog = Blogs.objects.all().order_by('-id')  
    return render(request, "dashboard/view_blog.html", {"blog": blog})

def deleteBlog(request, pk):
    blog = get_object_or_404(Blogs, pk=pk)
    blog.delete()
    messages.success(request, f"blog deleted successfully!")
    return redirect("view_blog")
def addTestimonial(request, pk=None):
    if pk:
        testimonial = get_object_or_404(Testimonial, pk=pk)
    else:
        testimonial = None

    if request.method == "POST":
        # Convert POST data to dict
        form_data = request.POST.dict()
        form_data.pop('csrfmiddlewaretoken', None)  # Remove CSRF token

        # Handle image upload
        image = request.FILES.get('imageUpload')
        if image:
            form_data['image'] = image

        if testimonial:  # Edit
            for key, value in form_data.items():
                setattr(testimonial, key, value)
            testimonial.save()
            messages.success(request, f"Testimonial '{testimonial.name}' updated successfully!")
        else:  # Add
            Testimonial.objects.create(**form_data)
            messages.success(request, f"Testimonial '{form_data.get('name')}' added successfully!")

        return redirect("view_testimonial")

    context = {"row": testimonial}
    return render(request, "dashboard/testimonial.html", context)

def viewTestimonial(request):
    testimonial = Testimonial.objects.all().order_by('-id')  
    return render(request, "dashboard/view_testimonial.html", {"testimonial": testimonial})

def deleteTestimonial(request, pk):
    testimonial = get_object_or_404(Testimonial, pk=pk)
    testimonial.delete()
    messages.success(request, f"Testimonial deleted successfully!")
    return redirect("view_testimonial")



def addProperty(request, pk=None):
    """Add or Edit Property"""
    property_obj = get_object_or_404(UserProperty, pk=pk) if pk else None

    if request.method == "POST":
        data = request.POST
        files = request.FILES

        # Country + Currency
        country = Country.objects.filter(id=data.get('country')).first()
        currency = country.currency if country else None

        # Required: looking_to
        looking_to = data.get('looking_to')
        if not looking_to or looking_to == "0":
            messages.error(request, "Please select what you are looking to.")
            return redirect(request.path)

        # Company and Property Type
        company = None
        if data.get('company_id'):
            company = RealEstateCompany.objects.filter(id=data.get('company_id')).first()

        property_type = None
        if data.get('property_type'):
            property_type = PropertyType.objects.filter(id=data.get('property_type')).first()

        # Helper to safely convert to int
        def safe_int(val):
            try:
                return int(val)
            except (TypeError, ValueError):
                return 0

        # Collect all property fields
        property_fields = {
            'name': data.get('name'),
            'city': data.get('city'),
            'locality': data.get('locality'),
            'sub_locality': data.get('sub_locality'),
            'apartment_name': data.get('apartment_name'),
            'address': data.get('address'),
            'bedrooms': safe_int(data.get('bedrooms')),
            'bathrooms': safe_int(data.get('bathrooms')),
            'balconies': safe_int(data.get('balconies')),
            'carpet_area': safe_int(data.get('carpet_area')),
            'area_unit': data.get('area_unit'),
            'lease': data.get('lease'),
            'available': data.get('available_from'),
            'rent_type': data.get('rent_type'),
            'rent_price': data.get('rent_price'),
            'maintenance_price': data.get('maintenance_price'),
            'possession': data.get('possession'),
            'possession_date': data.get('possession_date'),
            'available_date': data.get('available_date'),
            'ploat_area': data.get('ploat_area'),
            'ploat_no': data.get('ploat_no'),
            'loan': data.get('loan_available'),
            'builtup_area': safe_int(data.get('builtup_area')),
            'super_builtup_area': safe_int(data.get('super_builtup_area')),
            'furnishing_status': data.get('furnishing_status'),
            'expected_price': safe_int(data.get('expected_price')),
            'all_inclusive': bool(data.get('all_inclusive')),
            'price_negotiable': bool(data.get('price_negotiable')),
            'description': data.get('description'),
            'parking_spaces': safe_int(data.get('parking_spaces')),
            'parking_type': data.get('parking_type'),
            'facing': data.get('facing'),
            'latitude': data.get('latitude') or None,
            'longitude': data.get('longitude') or None,
            'looking_to': looking_to,
            'country': country,
            'currency': currency,
            'company': company,
            'property_type': property_type,
            'status':1
            
        }

        # Create or Update Property
        if property_obj:
            for key, value in property_fields.items():
                setattr(property_obj, key, value)
            property_obj.save()
            message_text = f"Property '{property_obj.name}' updated successfully!"
        else:
            property_obj = UserProperty.objects.create(**property_fields)
            message_text = f"Property '{property_obj.name}' added successfully!"

        # Handle Images
        if 'images' in files:
            for img in files.getlist('images'):
                UserPropertyImage.objects.create(property=property_obj, image=img)

        # Handle Video
        if 'video' in files:
            property_obj.video = files['video']

        # Handle Brochure
        if 'brochure' in files:
            property_obj.brochure = files['brochure']
        if 'image1' in files:
            property_obj.image1 = files['image1']
        if 'image2' in files:
            property_obj.image2 = files['image2']

        if 'image3' in files:
            property_obj.image3 = files['image3']

        property_obj.save()

        # Handle Amenities
        amenities_ids = data.getlist('amenities')
        if amenities_ids:
            property_obj.amenities.set(amenities_ids)

        # Handle Payment Plans
        UserPaymentPlan.objects.filter(property=property_obj).delete()
        plan_names = data.getlist('payment_name[]')
        plan_amounts = data.getlist('payment_amount[]')
        for name, amount in zip(plan_names, plan_amounts):
            if name and amount:
                UserPaymentPlan.objects.create(
                    property=property_obj,
                    payment_name=name,
                    payment_amount=safe_int(amount)
                )

        messages.success(request, message_text)
        return redirect("view_property")

    context = {
        "row": property_obj,
        "countries": Country.objects.all(),
        "companies": RealEstateCompany.objects.all(),
        "property_types": PropertyType.objects.all(),
        "amenities": Amenity.objects.all(),
    }
    return render(request, "dashboard/property.html", context)


def editProperty(request, pk):
    """Edit Existing Property"""
    property_obj = get_object_or_404(UserProperty, pk=pk)
    categories = [
        (1, 'Buy'),
        (2, 'Rent'),
        (3, 'Commercial Buy'),
        (4, 'Commercial Rent'),
        (5, 'New Project')
    ]

    if request.method == "POST":
        data = request.POST
        files = request.FILES

        # Get related objects
        country = Country.objects.filter(id=data.get('country')).first()
        currency = country.currency if country else None

        looking_to = data.get('looking_to')
        if not looking_to:
            messages.error(request, "Please select what you are looking to.")
            return redirect(request.path)

        company = RealEstateCompany.objects.filter(id=data.get('company_id')).first() if data.get('company_id') else None
        property_type = PropertyType.objects.filter(id=data.get('property_type')).first() if data.get('property_type') else None

        def safe_int(val):
            try:
                return int(val)
            except (TypeError, ValueError):
                return 0

        # ✅ Update property fields
        property_fields = {
            'name': data.get('name'),
            'city': data.get('city'),
            'locality': data.get('locality'),
            'sub_locality': data.get('sub_locality'),
            'apartment_name': data.get('apartment_name'),
            'address': data.get('address'),
            'bedrooms': safe_int(data.get('bedrooms')),
            'bathrooms': safe_int(data.get('bathrooms')),
            'balconies': safe_int(data.get('balconies')),
            'carpet_area': data.get('carpet_area'),
            'area_unit': data.get('area_unit'),
            'lease': data.get('lease'),
            'available_from': data.get('available_from'),
            'rent_type': data.get('rent_type'),
            'rent_price': safe_int(data.get('rent_price')),
            'maintenance_price': data.get('maintenance_price'),
            'possession': data.get('possession'),
            'possession_date': data.get('possession_date'),
            'available_date': data.get('available_date'),
            'ploat_area': data.get('ploat_area'),
            'ploat_no': data.get('ploat_no'),
            'loan_available': data.get('loan_available'),

            'builtup_area': data.get('builtup_area'),
            'super_builtup_area': data.get('super_builtup_area'),
            'furnishing_status': data.get('furnishing_status'),
            'expected_price': safe_int(data.get('expected_price')),
            'all_inclusive': bool(data.get('all_inclusive')),
            'price_negotiable': bool(data.get('price_negotiable')),
            'description': data.get('description'),
            'parking_spaces': data.get('parking_spaces'),
            'parking_type': data.get('parking_type'),
            'facing': data.get('facing'),
            'latitude': data.get('latitude') or None,
            'longitude': data.get('longitude') or None,
            'looking_to': looking_to,
            'country': country,
            'currency': currency,
            'company': company,
            'property_type': property_type,
            # 'user':"0"
        }

        for key, value in property_fields.items():
            setattr(property_obj, key, value)

        # ✅ Handle single file fields
        for img_field in ['image1', 'image2', 'image3', 'video', 'brochure']:
            if img_field in files:
                setattr(property_obj, img_field, files[img_field])

        # ✅ Handle multiple image uploads
        if 'images' in files:
            for img in files.getlist('images'):
                UserPropertyImage.objects.create(property=property_obj, image=img)

        property_obj.save()

        # ✅ Amenities (ManyToMany)
        selected_amenities = data.getlist('amenities')
        property_obj.amenities.set(selected_amenities)

        # ✅ Payment Plans
        UserPaymentPlan.objects.filter(property=property_obj).delete()
        plan_names = data.getlist('payment_name[]')
        plan_amounts = data.getlist('payment_amount[]')
        for name, amount in zip(plan_names, plan_amounts):
            if name and amount:
                UserPaymentPlan.objects.create(
                    property=property_obj,
                    payment_name=name,
                    payment_amount=amount
                )

        messages.success(request, f"Property '{property_obj.name}' updated successfully!")
        return redirect("view_property")

    # ✅ GET Request — prefill data
    context = {
        "row": property_obj,
        "categories": categories,
        "countries": Country.objects.all(),
        "companies": RealEstateCompany.objects.all(),
        "property_types": PropertyType.objects.all(),
        "amenities": Amenity.objects.all(),

        # Extra context for existing data
        "property_images": UserPropertyImage.objects.filter(property=property_obj),
        "selected_amenities": property_obj.amenities.values_list('id', flat=True),
        "payment_plans": UserPaymentPlan.objects.filter(property=property_obj),
    }

    return render(request, "dashboard/edit_property.html", context)


def viewProperty(request):
    property_list = UserProperty.objects.select_related('property_type', 'country') \
        .filter(user=None) \
        .order_by('-id')
    return render(request, "dashboard/view_property.html", {"property": property_list})

def delete_property_image(request, img_id):
    image = get_object_or_404(UserPropertyImage, id=img_id)
    property_id = image.property.id
    image.delete()
    messages.success(request, "Image deleted successfully!")
    return redirect("edit_property", pk=property_id)

def deleteProperty(request, pk):
    property = get_object_or_404(UserProperty, pk=pk)
    property.delete()
    messages.success(request, f"property deleted successfully!")
    return redirect("view_property")

def deleteUserProperty(request, pk):
    property = get_object_or_404(UserProperty, pk=pk)
    property.delete()
    messages.success(request, f"property deleted successfully!")
    return redirect("user_property")

# def ActiveProperty(request, pk, status):
#     property_obj = get_object_or_404(UserProperty, pk=pk)
#     property_obj.status = status
#     property_obj.save()

#     if status == 1:
#         messages.success(request, f"✅ Property activated successfully!")
#     else:
#         messages.warning(request, f"⚠️ Property deactivated successfully!")

#     return redirect("user_property")



def ActiveProperty(request, property_id, status):
    try:
        property_obj = UserProperty.objects.get(id=property_id)
       
        # If approving (status == 1), get expire_date from request
        if status == 1:
            expire_date_str = request.GET.get('expire_date')
            print(f"Expire date received: {expire_date_str}")  # Debug
            
            if expire_date_str:
                try:
                    property_obj.expire_at = datetime.strptime(expire_date_str, '%Y-%m-%d').date()
                    print(f"Date parsed successfully: {property_obj.expire_at}")  # Debug
                except ValueError as ve:
                    messages.error(request, f'Invalid date format: {str(ve)}')
                    return redirect('user_property')
            else:
                messages.warning(request, 'No expiration date provided!')
       
        property_obj.status = status
        property_obj.save()
        print(f"Property saved - ID: {property_obj.id}, Status: {property_obj.status}, Expire: {property_obj.expire_at}")  # Debug
       
        if status == 1:
            messages.success(request, f'Property approved successfully! Expiration date: {property_obj.expire_at}')
        elif status == 2:
            messages.success(request, 'Property rejected successfully!')
           
    except UserProperty.DoesNotExist:
        messages.error(request, 'Property not found!')
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        print(f"Exception occurred: {str(e)}")  # Debug
   
    return redirect('user_property')


def update_property_date(request, property_id):
    try:
        property_obj = get_object_or_404(UserProperty, id=property_id)
       
        expire_date_str = request.GET.get('expire_date')
        print(f"Update - Expire date received: {expire_date_str}")  # Debug
        print(f"Old expire date: {property_obj.expire_at}")  # Debug
        
        if expire_date_str:
            try:
                property_obj.expire_at = datetime.strptime(expire_date_str, '%Y-%m-%d').date()
                property_obj.save()
                print(f"New expire date: {property_obj.expire_at}")  # Debug
                messages.success(request, f'Expiration date updated successfully to {property_obj.expire_at}!')
            except ValueError as ve:
                messages.error(request, f'Invalid date format: {str(ve)}')
        else:
            messages.error(request, 'Please provide a valid expiration date!')
           
    except Exception as e:
        messages.error(request, f'Error: {str(e)}')
        print(f"Exception in update: {str(e)}")  # Debug
   
    return redirect('user_property')

def get_property_types(request, looking_to_id):
    """Return property types filtered by 'looking_to' choice."""
    types = PropertyType.objects.filter(looking_to=looking_to_id).values('id', 'name','plot')
    return JsonResponse(list(types), safe=False)
def get_property_type_detail(request, type_id):
    """Return details for one property type (used when user selects type)."""
    try:
        ptype = PropertyType.objects.get(id=type_id)
        return JsonResponse({
            'id': ptype.id,
            'name': ptype.name,
            'plot': ptype.plot
        })
    except PropertyType.DoesNotExist:
        return JsonResponse({'error': 'Property type not found'}, status=404)
def get_country_info(request, country_id):
    country = Country.objects.filter(id=country_id).first()
    if country:
        return JsonResponse({
            'name': country.name,
            'currency': country.currency or ''
        })
    return JsonResponse({'name': '', 'currency': ''})
def UserPropertyy(request):
    # Subquery to get the user's name based on user_id
    user_name_subquery = regesteruser.objects.filter(id=OuterRef('user')).values('name')[:1]

    property_list = UserProperty.objects.all().annotate(user_name=Subquery(user_name_subquery)).exclude(user=0).order_by('-id')

    return render(request, "dashboard/user_property.html", {"property": property_list})

def User(request):
    user = regesteruser.objects.all().order_by('-id')
    
    # Sirf wo agents jo manage_user_property ya is_subadmin hai
    agents = Agent.objects.all().order_by('-id')
    
    return render(request, "dashboard/view_user.html", {
        "user": user,
        "agents": agents
    })

@csrf_exempt
def assign_agent(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_id = data.get('user_id')
            agent_id = data.get('agent_id')
            
            # User aur Agent ko fetch karein
            user = regesteruser.objects.get(id=user_id)
            agent = Agent.objects.get(id=agent_id)
            
            # Check karein ki agent ke paas permission hai ya nahi
            if not (agent.manage_user_property or agent.is_subadmin):
                return JsonResponse({
                    'success': False,
                    'message': 'This agent does not have permission to manage users'
                })
            
            # Agent assign karein
            user.assign_id = agent.id
            user.save()
            
            return JsonResponse({
                'success': True,
                'message': 'Agent assigned successfully'
            })
            
        except regesteruser.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'User not found'
            })
        except Agent.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Agent not found'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })
    
    return JsonResponse({
        'success': False,
        'message': 'Invalid request method'
    })

def Contact(request):
    contact_list = Contactquery.objects.all().order_by('-id')
    return render(request, "dashboard/Contactquery.html", {"contact": contact_list})

def deleteContact(request, pk):
    contact = get_object_or_404(Contactquery, pk=pk)
    contact.delete()
    messages.success(request, f"Contact Query deleted successfully!")
    return redirect("view_contact")

def admin_logout(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('admin_login')