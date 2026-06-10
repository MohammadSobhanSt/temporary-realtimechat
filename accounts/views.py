from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login, logout, authenticate
from django.views import View
from .forms import UserRegistrationForm, UserLoginForm, UserProfileEditForm
from django.contrib import messages


class UserRegistrationView(View):
    template_name = 'accounts/register.html'
    form_class = UserRegistrationForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form":form})

    def post(self, request):
        form = self.form_class(request.POST)

        if form.is_valid():
            user = form.save()
            if user is not None:
                login(request, user)
                messages.success(request, 'Congrats you registered successfully 🎉. Thank you for choosing us :).', 'success')
                return redirect('chat:home')
            else:
                messages.error(request, "There was a problem during the proccess.", 'danger')
        return render(request, self.template_name, {"form":form})


class UserLoginView(View):
    template_name = 'accounts/login.html'
    form_class = UserLoginForm

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            messages.error(request, "You are already logged in :)...", 'danger')
            return redirect('chat:home')

        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form":form})

    def post(self, request):
        form = self.form_class(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username=cd['username'].lower(), password=cd['password'])

            if user is not None:
                login(request, user)
                messages.success(request, f'You logged in successfully. Welcome back dear {user.username} :).', 'success')

                return redirect('chat:home')

            else:
                messages.error(request, 'Invalid username or password. Please try again.', 'danger')
        return render(request, self.template_name, {"form":form})


class UserLogoutView(LoginRequiredMixin, View):
    def get(self, request):
        logout(request)
        messages.success(request, 'We hope you back successfully', 'success')
        return redirect('chat:home')


class UserDeleteView(LoginRequiredMixin, View):
    template_name = 'accounts/user_confirm_delete.html'
    
    def get(self, request):
        return render(request, self.template_name)
        
    def post(self, request):
        user = request.user
        user.delete()
        messages.info(request, "Your account has been deleted successfully.", 'info')
        return redirect("chat:home")


class UserProfileView(LoginRequiredMixin, View):
    template_name = 'accounts/profile.html'
    
    def get(self, request):
        user = get_object_or_404(User, username=request.user)
        return render(request, self.template_name, {'user':user})


class UserProfileEditView(LoginRequiredMixin, View):
    template_name = 'accounts/edit_profile.html'
    form_class = UserProfileEditForm

    def get(self, request):
        user = get_object_or_404(User, username=request.user)
        form = self.form_class(instance=user)
        return render(request, self.template_name, {"form":form})
        
    def post(self, request):
        user = get_object_or_404(User, username=request.user)
        form = self.form_class(request.POST,instance=user)
        
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile updated successfully", "success")
            return redirect("accounts:user-profile")
        else:
            messages.error(request, "There was an error during updating your profile. Try again later.", 'danger')
        
        return render(request, self.template_name, {"form":form})


class ProfileExploreView(View):
    template_name = 'accounts/profile_explore.html'
    
    def get(self, request, username):
        user = get_object_or_404(User, username=username)        
        return render(request, self.template_name, {"user":user})
