from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import redirect, render
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.utils.translation import gettext_lazy as _

from .forms import LoginForm, PasswordResetRequestForm, SetNewPasswordForm, UserProfileForm
from .models import User


def login_view(request):
    """
    Authenticates by email + password.
    On success sets the session and redirects to the dashboard (or ?next=).
    """
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    form = LoginForm(request.POST or None, request=request)

    if request.method == 'POST' and form.is_valid():
        user     = form.get_user()
        login(request, user)
        next_url = request.GET.get('next') or 'dashboard:index'
        return redirect(next_url)

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Logs the current user out and redirects to the login page."""
    if request.method == 'POST':
        logout(request)
        messages.info(request, _('You have been logged out successfully.'))
    return redirect('accounts:login')


def password_reset_view(request):
    """
    Accepts an email address.
    If a matching active account exists, emails a signed reset link.
    Always shows a neutral success message to prevent user enumeration.
    """
    form = PasswordResetRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        try:
            user  = User.objects.get(email__iexact=email, is_active=True)
            uid   = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            reset_url = request.build_absolute_uri(
                f'/accounts/password-reset-confirm/{uid}/{token}/'
            )
            send_mail(
                subject=str(_('Password Reset – MediCare Clinic')),
                message=(
                    str(_('Click the link below to reset your password:\n\n'))
                    + reset_url
                    + '\n\n'
                    + str(_('If you did not request this, ignore this email.'))
                ),
                from_email=None,          # uses DEFAULT_FROM_EMAIL
                recipient_list=[user.email],
                fail_silently=True,
            )
        except User.DoesNotExist:
            pass  # intentionally vague

        messages.success(
            request,
            _('If an account with that email exists, a reset link has been sent.'),
        )
        return redirect('accounts:password_reset')

    return render(request, 'accounts/password_reset.html', {'form': form})


def password_reset_confirm_view(request, uidb64, token):
    """
    Validates the uid/token from the reset link.
    If valid, renders a form for the user to set a new password.
    """
    try:
        uid  = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    token_valid = user is not None and default_token_generator.check_token(user, token)

    if not token_valid:
        messages.error(
            request,
            _('This password reset link is invalid or has already been used.'),
        )
        return redirect('accounts:password_reset')

    form = SetNewPasswordForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        user.set_password(form.cleaned_data['new_password1'])
        user.save(update_fields=['password'])
        messages.success(request, _('Password reset successfully. Please log in.'))
        return redirect('accounts:login')

    return render(
        request,
        'accounts/password_reset_confirm.html',
        {'form': form, 'uidb64': uidb64, 'token': token},
    )


@login_required
def profile_view(request):
    """Lets the authenticated user view and update their own profile."""
    form = UserProfileForm(
        request.POST  or None,
        request.FILES or None,
        instance=request.user,
    )

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, _('Your profile has been updated.'))
        return redirect('accounts:profile')

    return render(request, 'accounts/profile.html', {'form': form})
