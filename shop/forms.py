from django import forms
from django.contrib.auth.models import User
from .models import Profile, Product, is_registration_age_eligible

import re

PHONE_INPUT_ATTRS = {
    'class': 'form-control',
    'inputmode': 'numeric',
    'pattern': '[0-9]{10}',
    'maxlength': '10',
    'data-numeric-only': 'true',
    'autocomplete': 'tel',
}


def clean_mobile_number(phone):
    phone = phone.strip()
    if not re.fullmatch(r'[0-9]{10}', phone):
        raise forms.ValidationError("Please enter a 10-digit mobile number using numbers only.")
    if phone[0] not in '6789':
        raise forms.ValidationError("Mobile number must start with 6, 7, 8, or 9.")
    return phone


class UserRegistrationForm(forms.ModelForm):
    """
    Form for registering a new user with extended profile information
    and robust validation rules for academic and production standards.
    """
    full_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g. Aarav Sharma',
            'id': 'reg_full_name'
        })
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'name@example.com',
            'id': 'reg_email'
        })
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            **PHONE_INPUT_ATTRS,
            'placeholder': '10-digit mobile number (e.g. 9876543210)',
            'id': 'reg_phone'
        })
    )
    date_of_birth = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'reg_date_of_birth'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'At least 6 chars with letters & numbers',
            'id': 'reg_password'
        }),
        required=True
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Re-enter identical password',
            'id': 'reg_confirm_password'
        }),
        required=True
    )

    class Meta:
        model = User
        fields = ['username', 'email']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Choose username (min 4 chars)',
                'id': 'reg_username'
            }),
        }

    def clean_full_name(self):
        full_name = self.cleaned_data.get('full_name', '').strip()
        if len(full_name) < 3:
            raise forms.ValidationError("Full name must be at least 3 characters long.")
        if not re.match(r"^[A-Za-z\s.'-]+$", full_name):
            raise forms.ValidationError("Full name should only contain letters, spaces, and standard punctuation.")
        return full_name

    def clean_username(self):
        username = self.cleaned_data.get('username', '').strip()
        if len(username) < 4:
            raise forms.ValidationError("Username must be at least 4 characters long.")
        if not re.match(r"^[a-zA-Z0-9_]+$", username):
            raise forms.ValidationError("Username can only contain letters, numbers, and underscores.")
        
        # Reserved administrative keywords check
        reserved = ['admin', 'administrator', 'root', 'superuser', 'milletmart', 'staff']
        if username.lower() in reserved:
            raise forms.ValidationError(f"The username '{username}' is reserved. Please choose another.")

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose another.")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email', '').strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email

    def clean_phone(self):
        return clean_mobile_number(self.cleaned_data.get('phone', ''))

    def clean_date_of_birth(self):
        date_of_birth = self.cleaned_data['date_of_birth']
        if not is_registration_age_eligible(date_of_birth):
            raise forms.ValidationError(
                "You must be between 25 and 40 years old to register."
            )
        return date_of_birth

    def clean_password(self):
        password = self.cleaned_data.get('password', '')
        if len(password) < 6:
            raise forms.ValidationError("Password must be at least 6 characters long.")
        if not any(char.isdigit() for char in password):
            raise forms.ValidationError("Password must include at least one numerical digit.")
        if not any(char.isalpha() for char in password):
            raise forms.ValidationError("Password must include at least one letter.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match. Please re-enter identical passwords.")

        return cleaned_data


class UserLoginForm(forms.Form):
    """
    Login form accepting username or email and password.
    """
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username or Email', 'autofocus': True}),
        required=True
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter Password'}),
        required=True
    )


class UserProfileUpdateForm(forms.ModelForm):
    """
    Form to allow logged-in users to update their profile and personal details.
    """
    full_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs=PHONE_INPUT_ATTRS)
    )
    address = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 2})
    )
    city = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    district = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    pin_code = forms.CharField(
        max_length=10,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Profile
        fields = ['full_name', 'phone', 'address', 'city', 'district', 'pin_code']

    def clean_phone(self):
        return clean_mobile_number(self.cleaned_data.get('phone', ''))


class CheckoutForm(forms.Form):
    """
    Form for customer delivery information during checkout.
    """
    delivery_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name of Recipient'})
    )
    phone = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            **PHONE_INPUT_ATTRS,
            'placeholder': '10-digit mobile number',
        })
    )
    address = forms.CharField(
        required=True,
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'House / Flat / Street address'})
    )
    city = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'})
    )
    district = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'District'})
    )
    pin_code = forms.CharField(
        max_length=10,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '6-digit PIN code'})
    )

    def clean_phone(self):
        return clean_mobile_number(self.cleaned_data.get('phone', ''))


class ProductAdminForm(forms.ModelForm):
    """
    Product creation and editing form for Admin panel.
    """
    class Meta:
        model = Product
        fields = [
            'name', 'category', 'description', 'ingredients', 
            'health_benefits', 'weight', 'price', 'stock_quantity', 
            'minimum_stock', 'image', 'is_available'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Ragi Powder'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Brief product description'}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'e.g. 100% Whole Finger Millet'}),
            'health_benefits': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'e.g. Rich in Calcium, High Fiber, Controls Diabetes'}),
            'weight': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 500g'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'stock_quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'minimum_stock': forms.NumberInput(attrs={'class': 'form-control', 'min': '0'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
