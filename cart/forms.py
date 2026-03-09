from django import forms
from users.models import UserProfile


class CheckoutForm(forms.ModelForm):
    """Form for checkout with address and phone number"""
    payment_method = forms.ChoiceField(
        choices=[('online', 'Online Payment')],
        widget=forms.RadioSelect(attrs={'class': 'payment-method-radio'}),
        initial='online',
        required=True,
        label='Payment Method'
    )
    
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'address']
        widgets = {
            'phone_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your phone number',
                'required': True,
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your delivery address',
                'rows': 4,
                'required': True,
            }),
        }
        labels = {
            'phone_number': 'Phone Number',
            'address': 'Delivery Address',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['phone_number'].required = True
        self.fields['address'].required = True

