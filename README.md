# Task Management Application with Completion Reports

A Django-based Task Management System built with **custom JWT authentication** (no Django REST Framework).  
Users can update their tasks, submit completion reports, and admins/superadmins can monitor progress via a custom **Admin Panel**.

---

## Features

### Authentication
- JSON Web Token (JWT) based API authentication.
- Login via `POST /api/token/` (username + password).

### Roles & Permissions
- **SuperAdmin**
  - Manage Admins and Users (create, edit, delete, assign roles).
  - Assign users to Admins.
  - View and manage all tasks.
  - View all completion reports.
- **Admin**
  - Assign and manage tasks for their users.
  - View reports submitted by their users.
  - Cannot change roles.
- **User**
  - View tasks assigned to them.
  - Update their own task status.
  - Submit completion reports + worked hours when completing tasks.

### Task Workflow
- **Pending → In Progress → Completed**
- On completion, user **must provide**:
  - **Completion Report**: What was done, issues faced.
  - **Worked Hours**: Time spent on the task.

### Admin Panel
- Custom web interface (HTML + Bootstrap).
- SuperAdmins and Admins manage tasks and users.
- Different dashboards based on role.

---

### Tech Stack
- **Backend**: Django 
- **Database**: SQLite (default Django DB)
- **Authentication**: JWT via [PyJWT](https://pypi.org/project/PyJWT/)
- **Frontend (Panel)**: Django Templates + Bootstrap 5

---

## Installation & Setup

1. Clone the repo and move into folder:

   ```bash
   git clone https://github.com/Arjgorithmic/TaskManger.git
   cd task_manager
   ```
2. Create a virtual environment and install dependencies:
```bash
uv venv
source venv/bin/activate   
uv pip install -r requirements.txt
```
3. Run migrations:
```bash
python manage.py makemigrations
python manage.py migrate
```
4. Create a SuperAdmin user:
```bash
python manage.py createsuperuser
```
5. Then set their role inside Django shell:
```bash
python manage.py shell
>>> from accounts.models import User
>>> u = User.objects.get(username="your_username")
>>> u.role = 'superadmin'
>>> u.save()
>>> exit()
```
6. Start the development server:
```bash
python manage.py runserver
```

## Admin Panel (Web UI)

Accessible at: http://127.0.0.1:8000/panel/

Login with Django admin or user credentials.\
**Features:**\
SuperAdmin: Manage users/admins, view/manage all tasks, view reports.\
Admin: Assign/manage tasks for their users, view reports.