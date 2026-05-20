from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from datetime import date, timedelta
from django.db.models import Count
from .models import Task

#login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')

# signup
def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})
        user = User.objects.create_user(username=username, email=email, password=password)
        user.save()
        return redirect('login')
    return render(request, 'signup.html')

# logout
@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

# dashboard (default: All tasks view with optional priority filter)
@login_required
def dashboard(request):
    tasks = Task.objects.filter(user=request.user).order_by('completed', 'due_date')
    priority_filter = request.GET.get('priority', '')  # '' means All
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': 'All Tasks',
        'page': 'all',
        'priority_filter': priority_filter or 'All',
    })

# add task
@login_required
def add_task(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        due_date = request.POST.get('due_date')
        priority = request.POST.get('priority', 'Medium')
        Task.objects.create(
            user=request.user,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )
        return redirect('dashboard')
    return render(request, 'add_task.html')

# edit task
@login_required
def edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.title = request.POST.get('title')
        task.description = request.POST.get('description', '')
        task.due_date = request.POST.get('due_date')
        task.priority = request.POST.get('priority', 'Medium')
        task.completed = 'completed' in request.POST
        task.save()
        return redirect('dashboard')
    return render(request, 'edit_task.html', {'task': task})

# delete task
@login_required
def delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, user=request.user)
    if request.method == 'POST':
        task.delete()
        return redirect('dashboard')
    # simple GET -> show confirm page
    return render(request, 'delete_task.html', {'task': task})

# all task (separate route if preferred)
@login_required
def all_tasks(request):
    tasks = Task.objects.filter(user=request.user).order_by('completed', 'due_date')
    priority_filter = request.GET.get('priority', '')
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': 'All Tasks',
        'page': 'all',
        'priority_filter': priority_filter or 'All'
    })

# today
@login_required
def today_tasks(request):
    today = date.today()
    tasks = Task.objects.filter(user=request.user, due_date=today)
    priority_filter = request.GET.get('priority', '')
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': "Today's Tasks",
        'page': 'today',
        'priority_filter': priority_filter or 'All'
    })

# this week
@login_required
def this_week_tasks(request):
    today = date.today()
    end_week = today + timedelta(days=7)
    tasks = Task.objects.filter(user=request.user, due_date__range=[today, end_week])
    priority_filter = request.GET.get('priority', '')
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': "This Week's Tasks",
        'page': 'week',
        'priority_filter': priority_filter or 'All'
    })

# completed
@login_required
def completed_tasks(request):
    tasks = Task.objects.filter(user=request.user, completed=True)
    priority_filter = request.GET.get('priority', '')
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': 'Completed Tasks',
        'page': 'completed',
        'priority_filter': priority_filter or 'All'
    })

# overdue
@login_required
def overdue_tasks(request):
    today = date.today()
    tasks = Task.objects.filter(user=request.user, completed=False, due_date__lt=today)
    priority_filter = request.GET.get('priority', '')
    if priority_filter in ['High', 'Medium', 'Low']:
        tasks = tasks.filter(priority=priority_filter)
    return render(request, 'tasks.html', {
        'tasks': tasks,
        'heading': 'Overdue Tasks',
        'page': 'overdue',
        'priority_filter': priority_filter or 'All'
    })

# admin dashboard
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('dashboard')

    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(completed=True).count()
    pending_tasks = Task.objects.filter(completed=False).count()
    overdue_tasks = Task.objects.filter(due_date__lt=date.today(), completed=False).count()

    priority_summary = Task.objects.values('priority').annotate(total=Count('priority')).order_by('-total')
    recent_tasks = Task.objects.all().order_by('-id')[:5]

    context = {
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'pending_tasks': pending_tasks,
        'overdue_tasks': overdue_tasks,
        'priority_summary': priority_summary,
        'recent_tasks': recent_tasks
    }
    return render(request, 'admin_dashboard.html', context)
