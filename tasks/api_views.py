import json
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseForbidden, HttpResponseNotAllowed, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate
from django.shortcuts import get_object_or_404

from accounts.jwt_utils import create_access_token, decode_token
from accounts.models import User
from .models import Task
from django.conf import settings

def get_user_from_auth_header(request):
    auth = request.META.get('HTTP_AUTHORIZATION', '')
    if not auth:
        return None, 'Authorization header missing'
    parts = auth.split()
    if len(parts) != 2 or parts[0].lower() != 'bearer':
        return None, 'Invalid authorization header'
    token = parts[1]
    try:
        payload = decode_token(token)
    except ValueError as e:
        return None, str(e)
    try:
        user = User.objects.get(id=payload.get('user_id'))
    except User.DoesNotExist:
        return None, 'User not found'
    return user, None

@csrf_exempt
def token_obtain_pair(request):
    """
    POST /api/token/
    body: {"username": "...", "password": "..."}
    returns: {"access": "<jwt-token>"}
    """
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    try:
        data = json.loads(request.body)
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return JsonResponse({'detail': 'username and password required'}, status=400)
    user = authenticate(username=username, password=password)
    if user is None:
        return JsonResponse({'detail': 'Invalid credentials'}, status=400)
    token = create_access_token(user)
    return JsonResponse({'access': token})

@csrf_exempt
def api_tasks_list(request):
    """
    GET /api/tasks/ -> returns tasks assigned to logged-in user only
    """
    if request.method != 'GET':
        return HttpResponseNotAllowed(['GET'])
    user, err = get_user_from_auth_header(request)
    if not user:
        return JsonResponse({'detail': err}, status=401)
    tasks = Task.objects.filter(assigned_to=user).order_by('-created_at')
    data = []
    for t in tasks:
        data.append({
            'id': t.id,
            'title': t.title,
            'description': t.description,
            'assigned_to': t.assigned_to.username,
            'due_date': t.due_date.isoformat() if t.due_date else None,
            'status': t.status,
            'completion_report': t.completion_report,
            'worked_hours': str(t.worked_hours) if t.worked_hours is not None else None,
            'created_at': t.created_at.isoformat(),
            'updated_at': t.updated_at.isoformat(),
        })
    return JsonResponse(data, safe=False)

@csrf_exempt
def api_task_update(request, pk):
    """
    PUT /api/tasks/<pk>/ -> update status (assignee only). If status == 'completed', require completion_report & worked_hours.
    Accepts partial update; request body in JSON.
    """
    if request.method not in ['PUT', 'PATCH']:
        return HttpResponseNotAllowed(['PUT', 'PATCH'])
    user, err = get_user_from_auth_header(request)
    if not user:
        return JsonResponse({'detail': err}, status=401)
    task = get_object_or_404(Task, pk=pk)
    if task.assigned_to_id != user.id:
        return JsonResponse({'detail': 'Only assignee can update task.'}, status=403)
    try:
        data = json.loads(request.body)
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')
    status_val = data.get('status', task.status)
    # If changing to completed, ensure required fields
    if status_val == Task.STATUS_COMPLETED:
        completion_report = data.get('completion_report')
        worked_hours = data.get('worked_hours')
        if completion_report is None or str(completion_report).strip() == '':
            return JsonResponse({'detail': 'Completion report is required when marking task as Completed.'}, status=400)
        if worked_hours is None:
            return JsonResponse({'detail': 'Worked hours are required when marking task as Completed.'}, status=400)
        # try to parse worked_hours as float/decimal
        try:
            wh = float(worked_hours)
            if wh < 0:
                raise ValueError()
        except Exception:
            return JsonResponse({'detail': 'Worked hours must be a non-negative number.'}, status=400)
        task.completion_report = completion_report
        task.worked_hours = wh
    # update status and optionally other allowed fields through panel only; here we only allow status/update
    task.status = status_val
    task.save()
    return JsonResponse({
        'id': task.id,
        'title': task.title,
        'status': task.status,
        'completion_report': task.completion_report,
        'worked_hours': str(task.worked_hours) if task.worked_hours is not None else None,
    })

@csrf_exempt
def api_task_report(request, pk):
    """
    GET /api/tasks/<pk>/report/ -> Admins and SuperAdmins only; only for tasks marked Completed.
    """
    if request.method != 'GET':
        return HttpResponseNotAllowed(['GET'])
    user, err = get_user_from_auth_header(request)
    if not user:
        return JsonResponse({'detail': err}, status=401)
    task = get_object_or_404(Task, pk=pk)
    if task.status != Task.STATUS_COMPLETED:
        return JsonResponse({'detail': 'Task is not completed yet.'}, status=400)
    if user.role not in [User.ROLE_ADMIN, User.ROLE_SUPERADMIN]:
        return JsonResponse({'detail': 'Permission denied. Only Admins or SuperAdmins can view reports.'}, status=403)
    return JsonResponse({
        'task_id': task.id,
        'title': task.title,
        'completion_report': task.completion_report,
        'worked_hours': str(task.worked_hours) if task.worked_hours is not None else None,
    })
