from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django import forms
from django.contrib import messages
from accounts.models import User
from tasks.models import Task

class LoginForm(forms.Form):
    username = forms.CharField()
    password = forms.CharField(widget=forms.PasswordInput)

class UserForm(forms.ModelForm):
    password = forms.CharField(required=False, widget=forms.PasswordInput, help_text="Leave blank to keep existing password.")
    class Meta:
        model = User
        fields = ['username', 'email', 'role', 'assigned_admin', 'password']

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'due_date', 'status']

def panel_login(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            u = form.cleaned_data['username']
            p = form.cleaned_data['password']
            user = authenticate(username=u, password=p)
            if user:
                login(request, user)
                return redirect('panel:dashboard')
            else:
                messages.error(request, 'Invalid credentials')
    else:
        form = LoginForm()
    return render(request, 'panel/login.html', {'form': form})

@login_required
def panel_logout(request):
    logout(request)
    return redirect('panel:login')

@login_required
def dashboard(request):
    user = request.user
    if user.role == User.ROLE_SUPERADMIN:
        users_count = User.objects.count()
        tasks_count = Task.objects.count()
        return render(request, 'panel/superadmin_dashboard.html', {'users_count': users_count, 'tasks_count': tasks_count})
    elif user.role == User.ROLE_ADMIN:
        managed_users = request.user.managed_users.all()
        tasks = Task.objects.filter(assigned_to__in=managed_users)
        return render(request, 'panel/admin_dashboard.html', {'tasks': tasks, 'managed_users': managed_users})
    else:
        messages.error(request, "Access denied.")
        return redirect('panel:login')

# SuperAdmin user management:
@login_required
def user_list(request):
    if request.user.role != User.ROLE_SUPERADMIN:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    users = User.objects.all()
    return render(request, 'panel/user_list.html', {'users': users})

@login_required
def user_create(request):
    if request.user.role != User.ROLE_SUPERADMIN:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            u = form.save(commit=False)
            pw = form.cleaned_data.get('password')
            if pw:
                u.set_password(pw)
            else:
                u.set_unusable_password()
            u.save()
            messages.success(request, "User created.")
            return redirect('panel:user_list')
    else:
        form = UserForm()
    return render(request, 'panel/user_form.html', {'form': form})

@login_required
def user_edit(request, pk):
    if request.user.role != User.ROLE_SUPERADMIN:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    u = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        form = UserForm(request.POST, instance=u)
        if form.is_valid():
            u = form.save(commit=False)
            pw = form.cleaned_data.get('password')
            if pw:
                u.set_password(pw)
            u.save()
            messages.success(request, "User updated.")
            return redirect('panel:user_list')
    else:
        form = UserForm(instance=u)
    return render(request, 'panel/user_form.html', {'form': form, 'edit': True})

@login_required
def user_delete(request, pk):
    if request.user.role != User.ROLE_SUPERADMIN:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    u = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        u.delete()
        messages.success(request, "User deleted.")
        return redirect('panel:user_list')
    return render(request, 'panel/user_confirm_delete.html', {'user': u})

# Tasks:
@login_required
def task_list(request):
    user = request.user
    if user.role == User.ROLE_SUPERADMIN:
        tasks = Task.objects.all().order_by('-created_at')
    elif user.role == User.ROLE_ADMIN:
        managed_users = user.managed_users.all()
        tasks = Task.objects.filter(assigned_to__in=managed_users).order_by('-created_at')
    else:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    return render(request, 'panel/task_list.html', {'tasks': tasks})

@login_required
def task_create(request):
    if request.user.role not in [User.ROLE_ADMIN, User.ROLE_SUPERADMIN]:
        messages.error(request, "Permission denied.")
        return redirect('panel:dashboard')
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            new_task = form.save()
            messages.success(request, "Task created.")
            return redirect('panel:task_list')
    else:
        form = TaskForm()
        if request.user.role == User.ROLE_ADMIN:
            form.fields['assigned_to'].queryset = request.user.managed_users.all()
    return render(request, 'panel/task_form.html', {'form': form})

@login_required
def task_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.user.role == User.ROLE_SUPERADMIN:
        pass
    elif request.user.role == User.ROLE_ADMIN and task.assigned_to.assigned_admin_id != request.user.id:
        messages.error(request, "Permission denied.")
        return redirect('panel:task_list')
    return render(request, 'panel/task_view.html', {'task': task})
