from django import forms
from django.contrib.auth import authenticate
from django.utils.translation import gettext_lazy as _

from .models import User


class LoginForm(forms.Form):
    """
    Email + password login form.
    Fields are unstyled here; templates use widget_tweaks to add classes.
    """

    email = forms.EmailField(
        label=_('Email Address'),
        widget=forms.EmailInput(attrs={
            'placeholder': _('Enter your email'),
            'autofocus': True,
            'autocomplete': 'email',
        }),
    )
    password = forms.CharField(
        label=_('Password'),
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Enter your password'),
            'autocomplete': 'current-password',
        }),
    )

    def __init__(self, *args, **kwargs):
        self.request = kwargs.pop('request', None)
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        email    = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            self._user = authenticate(
                request=self.request,
                username=email,
                password=password,
            )
            if self._user is None:
                raise forms.ValidationError(
                    _('Invalid email or password. Please try again.')
                )
            if not self._user.is_active:
                raise forms.ValidationError(
                    _('This account has been deactivated. Contact your administrator.')
                )
        return cleaned_data

    def get_user(self):
        return getattr(self, '_user', None)


class PasswordResetRequestForm(forms.Form):
    """Accepts an email address to begin a password-reset flow."""

    email = forms.EmailField(
        label=_('Email Address'),
        widget=forms.EmailInput(attrs={
            'placeholder': _('Enter your registered email'),
            'autofocus': True,
            'autocomplete': 'email',
        }),
    )

    def clean_email(self):
        # Normalise but do not reveal whether the address is registered.
        return self.cleaned_data['email'].lower().strip()


class SetNewPasswordForm(forms.Form):
    """Lets a user choose a new password after clicking a reset link."""

    new_password1 = forms.CharField(
        label=_('New Password'),
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Enter new password'),
            'autocomplete': 'new-password',
        }),
    )
    new_password2 = forms.CharField(
        label=_('Confirm New Password'),
        widget=forms.PasswordInput(attrs={
            'placeholder': _('Confirm new password'),
            'autocomplete': 'new-password',
        }),
    )

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('new_password1')
        p2 = cleaned_data.get('new_password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError(_('The two passwords do not match.'))
        return cleaned_data


class UserProfileForm(forms.ModelForm):
    """Allows a logged-in user to update their own profile information."""

    class Meta:
        model  = User
        fields = ['first_name', 'last_name', 'username', 'phone', 'profile_picture']
        labels = {
            'first_name':      _('First Name'),
            'last_name':       _('Last Name'),
            'username':        _('Username'),
            'phone':           _('Phone Number'),
            'profile_picture': _('Profile Picture'),
        }
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': _('First name')}),
            'last_name':  forms.TextInput(attrs={'placeholder': _('Last name')}),
            'username':   forms.TextInput(attrs={'placeholder': _('Username (optional)')}),
            'phone':      forms.TextInput(attrs={'placeholder': _('Phone number')}),
        }
