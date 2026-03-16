from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import UserProfile


class SignUpForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'nexus-input',
            'placeholder': 'Email address'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'nexus-input'
            field.widget.attrs['placeholder'] = field.label


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['display_name', 'bio', 'avatar', 'cover_image', 'website', 'location']
        widgets = {
            'display_name': forms.TextInput(attrs={'class': 'nexus-input'}),
            'bio': forms.Textarea(attrs={'class': 'nexus-input', 'rows': 3}),
            'website': forms.URLInput(attrs={'class': 'nexus-input'}),
            'location': forms.TextInput(attrs={'class': 'nexus-input'}),
        }