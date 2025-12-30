from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from .models import Booking, UserProfile

class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['space', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'end_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'space': forms.HiddenInput(),
        }

    def clean(self):
        cleaned_data = super().clean()
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')

        if start_time and end_time and start_time >= end_time:
            raise forms.ValidationError("End time must be after start time.")
        
        return cleaned_data

class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True, label="نام")
    last_name = forms.CharField(max_length=30, required=True, label="نام خانوادگی")
    email = forms.EmailField(max_length=254, required=True, label="ایمیل")
    national_id = forms.CharField(
        max_length=10, 
        required=True, 
        label="کد ملی",
        help_text="کد ملی 10 رقمی"
    )
    phone_number = forms.CharField(
        max_length=11, 
        required=True, 
        label="شماره موبایل",
        validators=[RegexValidator(r'^09\d{9}$', 'شماره موبایل باید با 09 شروع شود و 11 رقم باشد.')]
    )
    gender = forms.ChoiceField(choices=UserProfile.Gender.choices, label="جنسیت")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('first_name', 'last_name', 'email')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
            UserProfile.objects.create(
                user=user,
                national_id=self.cleaned_data['national_id'],
                phone_number=self.cleaned_data['phone_number'],
                gender=self.cleaned_data['gender']
            )
        return user
