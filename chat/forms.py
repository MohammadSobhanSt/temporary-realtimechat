from django import forms
from .models import Group


class UserSearchForm(forms.Form):
    search = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter a username...',
            'autofocus': 'autofocus'
        })
    )

class GroupSearchForm(forms.Form):
    search = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter a group name...',
            'autofocus': 'autofocus'
        })
    )


class CreateGroupForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Make it private if you want"
        }),
        required=False
    )
    
    class Meta:
        model = Group
        fields = ["name", "password"]
        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "A name for your group"
            }),
        }

class PasswordVerificationForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class":"form-control"}))
