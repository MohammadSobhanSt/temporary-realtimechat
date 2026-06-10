from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from .forms import UserSearchForm, GroupSearchForm, CreateGroupForm, PasswordVerificationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from .models import Group
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password


class ChatroomView(LoginRequiredMixin, View):
    template_name = "chat/chatroom.html"

    def get(self, request, username):
        user = get_object_or_404(User, username=username)
        sender = request.user.username
        return render(request, self.template_name, {"receiver":user,
                                                    "sender":sender})

class UserSearchView(View):
    form_class = UserSearchForm
    template_name = 'chat/home.html'
    
    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form":form})
        
    def post(self, request):
        form = self.form_class(request.POST)
        users = None
        
        if form.is_valid():
            cd = form.cleaned_data
            users = User.objects.filter(username__icontains=cd['search'])
            
        return render(request, self.template_name, {"users":users, "form":form})


class GroupSearchView(View):
    form_class = GroupSearchForm
    template_name = 'chat/group_find.html'
    
    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form":form})
        
    def post(self, request):
        form = self.form_class(request.POST)
        groups = None

        if form.is_valid():
            cd = form.cleaned_data
            groups = Group.objects.filter(name__icontains=cd['search'])
            
        return render(request, self.template_name, {"groups":groups, "form":form})
        

class GroupRoomView(LoginRequiredMixin, View):
    template_name = "chat/grouproom.html"
    form_class = PasswordVerificationForm

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        group_id = kwargs["group_id"]
        self.group = get_object_or_404(Group, pk=group_id)
        self.has_password = bool(self.group.password)

    def get(self, request, group_id, group_slug):
        session_key = f"entered_password_{group_id}"

        if self.has_password and not request.session.get(session_key, False):
            form = self.form_class()
            return render(request, 'chat/verify.html', {"form":form})
        else:
            context = {
                "group": self.group,
                "sender": request.user.username,
            }
            return render(request, self.template_name, context)

    def post(self, request, group_id, group_slug):
        form = self.form_class(request.POST)
        session_key = f"entered_password_{group_id}"

        if form.is_valid():
            cd = form.cleaned_data
            user_input = cd['password']

            if check_password(user_input, self.group.password):
                request.session[session_key] = True
                return redirect("chat:grouproom", self.group.pk, self.group.slug)

            else:
                messages.error(request, "Password doesn't match.", "danger")
                return render(request, "chat/verify.html", {"form":form})

        return render(request, 'chat/verify.html', {"form": form})


class CreateGroupView(LoginRequiredMixin, View):
    template_name = "chat/create_group.html"
    form_class = CreateGroupForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form":form})

    def post(self, request):
        form = self.form_class(request.POST)

        if form.is_valid():
            cd = form.cleaned_data

            input_password = cd['password']
            password = make_password(input_password)

            group = Group.objects.create(name=cd["name"], owner=request.user, password=password)
            request.session[f"entered_password_{group.pk}"] = True
            messages.success(request, "Congrats your group created successfully.", "success")
            return redirect("chat:grouproom", group.pk, group.slug)

        return render(request, self.template_name, {"form":form})


class GroupListView(LoginRequiredMixin, View):
    template_name = "chat/group_list.html"

    def get(self, request):
        groups = Group.objects.filter(owner=request.user)
        return render(request, self.template_name, {"groups":groups})
