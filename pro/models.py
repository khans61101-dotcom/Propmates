from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.conf import settings
from smart_selects.db_fields import ChainedForeignKey
from django.utils import timezone

# ----------------- Custom User -----------------
class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)   # 🔑 Password hashing
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'     # login field
    REQUIRED_FIELDS = ['full_name']

    def __str__(self):
        return self.email


# ----------------- Property Type -----------------
class PropertyType(models.Model):
    LOOKING_TO_CHOICES = (
        (1, "Buy"),
        (2, "Rent"),
        (3, "Commercial Rent"),
        (4, "Commercial Buy"),
        (5, "New Project"),
    )

    looking_to = models.IntegerField(choices=LOOKING_TO_CHOICES)
    name = models.CharField(max_length=100)
    plot = models.IntegerField(default=0)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.get_looking_to_display()})"
        


# ----------------- Amenity -----------------
class Amenity(models.Model):
    name = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Amenity"
        verbose_name_plural = "Amenities"

    def __str__(self):
        return self.name


# ----------------- Country -----------------
class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, blank=True, null=True)
    currency = models.CharField(max_length=20, blank=True, null=True) 
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name


# ----------------- Slider -----------------
class Slider(models.Model):
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to="sliders/")
    paragraph = models.TextField(help_text="Max 30 words")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ----------------- Blogs -----------------
class Blogs(models.Model):
    meta_title = models.CharField(max_length=255)
    meta_description = models.TextField(blank=True, null=True)
    title = models.CharField(max_length=255)
    image = models.ImageField(upload_to="blog/", null=True, blank=True)
    post_by = models.CharField(max_length=150, blank=True, null=True)
    about = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "Blog"
        verbose_name_plural = "Blogs"
    def __str__(self):
        return self.title


# ----------------- Testimonial -----------------
class Testimonial(models.Model):
    name = models.CharField(max_length=255)
    image = models.ImageField(upload_to="testimonial/", null=True, blank=True)
    address = models.CharField(max_length=150, blank=True, null=True)
    message = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name   # 🔥 Fixed (was self.title before)


# ----------------- Real Estate Company -----------------
class RealEstateCompany(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    image = models.ImageField(upload_to="company/", null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    registration_number = models.CharField(max_length=100, unique=True)
    address = models.TextField(blank=True, null=True)
    experience_years = models.PositiveIntegerField(default=0, help_text="No. of years of experience")
    about = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        verbose_name = "Real Estate Company"
        verbose_name_plural = "Real Estate Companies"

    def __str__(self):
        return self.name

# ----------------- Real Estate Company -----------------
class regesteruser(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True, unique=True)
    
    password = models.CharField(max_length=100, blank=True)

    address = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    city = models.CharField(max_length=100, blank=True)
    pincode = models.CharField(max_length=100, blank=True)
    provider = models.CharField(max_length=100,  blank=True)

    provider_id = models.IntegerField(  blank=True,null=True)
    status = models.IntegerField(default=0)
    property_limit = models.IntegerField(default=0)
  

    image = models.ImageField(upload_to="user_images/",
                              null=True, blank=True)
    company_register_no = models.CharField(max_length=255, blank=True, null=True)
    

    cp_name = models.CharField(max_length=255, blank=True, null=True)
    cp_email = models.EmailField(blank=True, null=True)
    cp_phone = models.CharField(max_length=15, blank=True, null=True)
    cp_designation = models.CharField(max_length=100, blank=True, null=True)
    assign_id = models.IntegerField(default=0)
    status = models.IntegerField(default=0)
    user_type = models.IntegerField(default=0)
    is_verified = models.BooleanField(default=False)

    created_at = models.DateField(auto_now_add=True)
    class Meta:
        verbose_name = "Registered User"
        verbose_name_plural = "Registered Users"

    def __str__(self):
        return self.name


# ----------------- Agent -----------------
class Agent(models.Model):
   
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=15)
    image = models.ImageField(upload_to="agents/", null=True, blank=True)
    email = models.EmailField(unique=True)
    experience_years = models.PositiveIntegerField(default=0)
    

    closed_deals = models.PositiveIntegerField(default=0, help_text="Total closed deals")
    country = models.CharField(max_length=255, blank=True)
    state = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=255, blank=True)
    password = models.CharField(max_length=255, blank=True)

    pincode = models.CharField(max_length=255, blank=True)

    address = models.TextField(blank=True, null=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.0, help_text="Rating out of 5")

    created_at = models.DateTimeField(auto_now_add=True)
    is_subadmin = models.IntegerField(default=0)

    manage_user = models.IntegerField(default=0)
    manage_user_property = models.IntegerField(default=0)

    manage_company = models.IntegerField(default=0)
    manage_property = models.IntegerField(default=0)


    class Meta:
        verbose_name = "Our Team"
        verbose_name_plural = "Our Team"
    def __str__(self):
        return f"{self.name} - {self.email}"

class Leadquery(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
   

    class Meta:
        verbose_name = "Contact Query"
        verbose_name_plural = "Contact Queries"

    def __str__(self):
        return f"{self.name} - {self.email}"
    
class Contactquery(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField()
    phone = models.CharField(max_length=15, blank=True, null=True)
    subject = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
   

    class Meta:
        verbose_name = "Contact Query"
        verbose_name_plural = "Contact Queries"

    def __str__(self):
        return f"{self.name} - {self.email}"

# ----------------- Property -----------------
class Property(models.Model):
    LOOKING_TO_CHOICES = (
        (1, "Buy"),
        (2, "Rent"),
        (3, "Commercial Rent"),
        (4, "Commercial Buy"),
        (5, "New Project"),
    )

    user = models.IntegerField(default=0
    )
    # Property model
    agent = models.ForeignKey(
    "Agent", on_delete=models.SET_NULL,
    null=True, blank=True, related_name="property_agent_set"
)
    company = models.ForeignKey(
    "RealEstateCompany", on_delete=models.SET_NULL,
    null=True, blank=True, related_name="property_company_set"
)
    property_type = models.ForeignKey(
    "PropertyType", on_delete=models.CASCADE,
    null=True, blank=True, related_name="property_type_set"
)
    country = models.ForeignKey(
    "Country", on_delete=models.SET_NULL,
    null=True, blank=True, related_name="property_country_set"
)
    amenities = models.ManyToManyField(
    "Amenity", blank=True, related_name="property_amenities_set"
)

    name = models.CharField(max_length=255, blank=True, null=True)
    looking_to = models.IntegerField(choices=LOOKING_TO_CHOICES)

    
    city = models.CharField(max_length=100)
    locality = models.CharField(max_length=100)
    sub_locality = models.CharField(max_length=100, blank=True, null=True)
    apartment_name = models.CharField(max_length=150, blank=True, null=True)
    house_no = models.CharField(max_length=50, blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)

    currency = models.CharField(max_length=10, blank=True, null=True)
    lease = models.CharField(max_length=20,default=0, null=True)
    possession = models.CharField(max_length=20,default=0, null=True)
    possession_date = models.CharField(max_length=20,default=0, null=True)
    available = models.CharField(max_length=20,default=0, null=True)

    available_date = models.CharField(max_length=20,default=0, null=True)
    age = models.CharField(max_length=20,default=0, null=True)
    flooring = models.CharField(max_length=20,default=0, null=True)
    floor_no = models.CharField(max_length=20,default=0, null=True)
    total_floors = models.CharField(max_length=20,default=0, null=True)


    lift = models.CharField(max_length=20,default=0, null=True)
    office_type = models.CharField(max_length=20,default=0, null=True)

    bedrooms = models.IntegerField(default=0, null=True)
    bathrooms = models.IntegerField(default=0, null=True)
    balconies = models.IntegerField(default=0, null=True)
    area_unit = models.CharField(max_length=20,default=0)
    carpet_area = models.FloatField(help_text="Area in sq.ft", null=True)
    ploat_area = models.FloatField(help_text="Area in sq.ft",default=0, null=True)
    ploat_no = models.IntegerField(default=0, null=True)

    loan = models.CharField(max_length=20,default=0, null=True)


    builtup_area = models.FloatField(blank=True, null=True)
    super_builtup_area = models.FloatField(blank=True, null=True)
    furnishing_status = models.CharField(max_length=20, null=True)
    expected_price = models.FloatField(blank=True, null=True)
    rent_type = models.CharField(max_length=20,default=0, null=True)
    rent_price = models.FloatField(blank=True, null=True)
    maintenance_price = models.FloatField(blank=True, null=True)


    price_per_sqft = models.FloatField(blank=True, null=True)
    all_inclusive = models.BooleanField(default=False, null=True)
    price_negotiable = models.BooleanField(default=True, null=True)
    description = models.TextField(blank=True, null=True)
    brochure = models.FileField(upload_to="pdfs/", blank=True, null=True)
    image2 = models.FileField(upload_to="property_images/", blank=True, null=True)
    image3 = models.FileField(upload_to="property_images/", blank=True, null=True)

    video = models.FileField(upload_to="videos/", blank=True, null=True)


    parking_spaces = models.IntegerField(default=0, null=True)
    parking_type = models.CharField(max_length=50, blank=True, null=True)
    facing = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.IntegerField(default=0)
# ----------------- Payment Plan -----------------
class UserPaymentPlan(models.Model):
    property = models.ForeignKey(   # <-- Add relation to Property
        "UserProperty",
        on_delete=models.CASCADE,
        related_name="payment_plans"
    )
    payment_name = models.CharField(max_length=255)
    payment_amount = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Payment Plan"
        verbose_name_plural = "Payment Plans"

    def __str__(self):
        return f"{self.payment_name} - {self.payment_amount}"



class UserPropertyImage(models.Model):
    property = models.ForeignKey(
        "UserProperty", on_delete=models.CASCADE, related_name="images_set"
    )
    image = models.ImageField(upload_to="property_images/")
    created_at = models.DateTimeField(auto_now_add=True)
class UserProperty(models.Model):
    LOOKING_TO_CHOICES = (
        (1, "Buy"),
        (2, "Rent"),
        (3, "Commercial Rent"),
        (4, "Commercial Buy"),
        (5, "New Project"),
    )

    user = models.ForeignKey(
    "regesteruser",          # your user model
    on_delete=models.SET_NULL,  # if user is deleted, set to null
    related_name="user_properties",
    null=True,  # allow null
    blank=True  # allow empty in forms/admin
)

    company = models.ForeignKey(
        "RealEstateCompany", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="properties"
    )
    agent = models.ForeignKey(
        "Agent", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="properties"
    )

    name = models.CharField(max_length=255, blank=True, null=True)
    looking_to = models.IntegerField(choices=LOOKING_TO_CHOICES)

    property_type = models.ForeignKey(
        "PropertyType", on_delete=models.CASCADE,
        null=True, blank=True, related_name="properties"
    )

    country = models.ForeignKey(
        "Country", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="properties"
    )
    city = models.CharField(max_length=100)
    locality = models.CharField(max_length=100)
    sub_locality = models.CharField(max_length=100, blank=True, null=True)
    apartment_name = models.CharField(max_length=150, blank=True, null=True)
    house_no = models.CharField(max_length=50, blank=True, null=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)

    currency = models.CharField(max_length=10, blank=True, null=True)
    lease = models.CharField(max_length=20,default=0, null=True)
    possession = models.CharField(max_length=20,default=0, null=True)
    possession_date = models.CharField(max_length=20,default=0, null=True)
    available = models.CharField(max_length=20,default=0, null=True)

    available_date = models.CharField(max_length=20,default=0, null=True)
    age = models.CharField(max_length=20,default=0, null=True)
    flooring = models.CharField(max_length=20,default=0, null=True)
    floor_no = models.CharField(max_length=20,default=0, null=True)
    total_floors = models.CharField(max_length=20,default=0, null=True)


    lift = models.CharField(max_length=20,default=0, null=True)
    office_type = models.CharField(max_length=20,default=0, null=True)

    bedrooms = models.IntegerField(default=0, null=True)
    bathrooms = models.IntegerField(default=0, null=True)
    balconies = models.IntegerField(default=0, null=True)
    area_unit = models.CharField(max_length=20,default=0)
    carpet_area = models.FloatField(help_text="Area in sq.ft", null=True)
    ploat_area = models.FloatField(help_text="Area in sq.ft",default=0, null=True)
    ploat_no = models.IntegerField(default=0, null=True)

    loan = models.CharField(max_length=20,default=0, null=True)


    builtup_area = models.FloatField(blank=True, null=True)
    super_builtup_area = models.FloatField(blank=True, null=True)
    furnishing_status = models.CharField(max_length=20, null=True)
    expected_price = models.FloatField(blank=True, null=True)
    rent_type = models.CharField(max_length=20,default=0, null=True)
    rent_price = models.FloatField(blank=True, null=True)
    maintenance_price = models.FloatField(blank=True, null=True)


    price_per_sqft = models.FloatField(blank=True, null=True)
    all_inclusive = models.BooleanField(default=False, null=True)
    price_negotiable = models.BooleanField(default=True, null=True)
    description = models.TextField(blank=True, null=True)
    brochure = models.FileField(upload_to="pdfs/", blank=True, null=True)
    image2 = models.FileField(upload_to="property_images/", blank=True, null=True)
    image3 = models.FileField(upload_to="property_images/", blank=True, null=True)

    video = models.FileField(upload_to="videos/", blank=True, null=True)

    amenities = models.ManyToManyField("Amenity", blank=True, related_name="properties")

    parking_spaces = models.IntegerField(default=0, null=True)
    parking_type = models.CharField(max_length=50, blank=True, null=True)
    facing = models.CharField(max_length=20, blank=True, null=True)
    created_at = models.DateField(auto_now_add=True)
    expire_at = models.DateField(blank=True, null=True)

    updated_at = models.DateTimeField(auto_now=True)
    status = models.IntegerField(default=0)

    # ----------------- Payment Plan -----------------


class PaymentPlan(models.Model):
    property = models.ForeignKey(   # <-- Add relation to Property
        "UserProperty",
        on_delete=models.CASCADE,
        related_name="payment_planss"
    )
    payment_name = models.CharField(max_length=255)
    payment_amount = models.IntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Payment Plan"
        verbose_name_plural = "Payment Plans"

    def __str__(self):
        return f"{self.payment_name} - {self.payment_amount}"

class PropertyImage(models.Model):
    property = models.ForeignKey(
        "UserProperty", on_delete=models.CASCADE, related_name="imagess_set"
    )
    image = models.ImageField(upload_to="property_images/")
    created_at = models.DateTimeField(auto_now_add=True)