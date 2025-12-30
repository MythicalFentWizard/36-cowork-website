from django import forms
from .models import CafeOrder
from django.contrib.auth.models import User

class CafeOrderForm(forms.ModelForm):
    user = forms.ModelChoiceField(
        queryset=User.objects.all(), 
        required=False, 
        label="کاربر (عضو)",
        widget=forms.Select(attrs={'class': 'form-control select2'})
    )
    
    class Meta:
        model = CafeOrder
        fields = ['user', 'table_number']
        widgets = {
            'table_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'شماره میز یا مهمان'}),
        }
        labels = {
            'table_number': 'شماره میز / نام مهمان',
        }
