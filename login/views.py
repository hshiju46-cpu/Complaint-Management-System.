from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.hashers import make_password
from .models import User

# Create your views here.

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        user = authenticate(request, email=email, password=password)
        if user is not None:
            auth_login(request, user)
            messages.success(request, f'Welcome back, {user.fullname or user.email}!')
            return redirect('home')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'login.html')


def home_view(request):
    return render(request, 'home.html')


def register_view(request):
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password = request.POST.get('password')
        cpassword = request.POST.get('cpassword')
        profile = request.FILES.get('profile')

        if password != cpassword:
            messages.error(request, 'Passwords do not match.')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email is already registered.')
            return redirect('register')

        user = User.objects.create(
            fullname=fullname,
            email=email,
            phone=phone,
            address=address,
            password=make_password(password),
            profile=profile,
            role='user',  # Default role for public registration
            status='active'
        )
        
        messages.success(request, 'Registration successful! Please log in.')
        return redirect('login')

    return render(request, 'register.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been successfully logged out.')
    return redirect('home')


from .models import User, ComplaintCategory, Complaint

# --- Dashboard Views ---

def admin_dashboard(request):
    if request.user.is_authenticated and request.user.role == 'admin':
        context = {
            'total_complaints': Complaint.objects.count(),
            'pending_complaints': Complaint.objects.filter(status='Pending').count(),
            'resolved_complaints': Complaint.objects.filter(status='Resolved').count(),
            'total_officers': User.objects.filter(role='officer').count(),
            'recent_complaints': Complaint.objects.all().order_by('-created_at')[:5]
        }
        return render(request, 'admin_dashboard.html', context)
    return redirect('login')


def manage_officers(request):
    if not (request.user.is_authenticated and request.user.role == 'admin'):
        return redirect('login')

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            fullname = request.POST.get('fullname')
            email = request.POST.get('email')
            password = request.POST.get('password')
            
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email is already in use.')
            else:
                User.objects.create(
                    fullname=fullname,
                    email=email,
                    password=make_password(password),
                    role='officer',
                    status='active'
                )
                messages.success(request, 'Officer account created successfully.')
                
        elif action == 'delete':
            officer_id = request.POST.get('officer_id')
            User.objects.filter(id=officer_id, role='officer').delete()
            messages.success(request, 'Officer account deleted.')

        return redirect('manage_officers')

    officers = User.objects.filter(role='officer').order_by('-id')
    return render(request, 'manage_officers.html', {'officers': officers})


def manage_categories(request):
    if not (request.user.is_authenticated and request.user.role == 'admin'):
        return redirect('login')

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'add':
            name = request.POST.get('name')
            description = request.POST.get('description')
            
            if ComplaintCategory.objects.filter(name__iexact=name).exists():
                messages.error(request, f'Category "{name}" already exists.')
            else:
                ComplaintCategory.objects.create(name=name, description=description)
                messages.success(request, 'Category created successfully.')
                
        elif action == 'delete':
            category_id = request.POST.get('category_id')
            ComplaintCategory.objects.filter(id=category_id).delete()
            messages.success(request, 'Category deleted successfully.')

        return redirect('manage_categories')

    categories = ComplaintCategory.objects.all().order_by('-id')
    return render(request, 'manage_categories.html', {'categories': categories})


def assign_complaints(request):
    if not (request.user.is_authenticated and request.user.role == 'admin'):
        return redirect('login')

    if request.method == 'POST':
        complaint_id = request.POST.get('complaint_id')
        officer_id = request.POST.get('officer_id')
        
        if complaint_id and officer_id:
            complaint = Complaint.objects.filter(id=complaint_id).first()
            officer = User.objects.filter(id=officer_id, role='officer').first()
            
            if complaint and officer:
                complaint.assigned_officer = officer
                
                # Automatically move from Pending to In Progress when assigned
                if complaint.status == 'Pending':
                    complaint.status = 'In Progress'
                    
                complaint.save()
                messages.success(request, f'Complaint #{complaint.id} assigned to {officer.fullname}.')
            else:
                messages.error(request, 'Invalid complaint or officer selection.')
        
        return redirect('assign_complaints')

    complaints = Complaint.objects.all().order_by('-created_at')
    officers = User.objects.filter(role='officer')
    
    return render(request, 'assign_complaints.html', {
        'complaints': complaints,
        'officers': officers
    })


def officer_dashboard(request):
    if request.user.is_authenticated and request.user.role == 'officer':
        assigned_complaints = Complaint.objects.filter(assigned_officer=request.user).order_by('-updated_at')
        
        context = {
            'assigned_count': assigned_complaints.count(),
            'pending_count': assigned_complaints.filter(status='Pending').count(),
            'in_progress_count': assigned_complaints.filter(status='In Progress').count(),
            'resolved_count': assigned_complaints.filter(status='Resolved').count(),
            'assigned_complaints': assigned_complaints
        }
        return render(request, 'officer_dashboard.html', context)
    return redirect('login')

def officer_charts(request):
    if request.user.is_authenticated and request.user.role == 'officer':
        assigned_complaints = Complaint.objects.filter(assigned_officer=request.user)
        
        context = {
            'pending_count': assigned_complaints.filter(status='Pending').count(),
            'in_progress_count': assigned_complaints.filter(status='In Progress').count(),
            'resolved_count': assigned_complaints.filter(status='Resolved').count(),
        }
        return render(request, 'officer_charts.html', context)
    return redirect('login')


def update_complaint(request, id):
    if not (request.user.is_authenticated and request.user.role == 'officer'):
        return redirect('login')
        
    complaint = Complaint.objects.filter(id=id, assigned_officer=request.user).first()
    if not complaint:
        messages.error(request, 'Complaint not found or not assigned to you.')
        return redirect('officer_dashboard')

    if request.method == 'POST':
        status = request.POST.get('status')
        proof_of_work = request.FILES.get('proof_of_work')
        
        has_proof = bool(proof_of_work) or bool(complaint.proof_of_work)
        if status == 'Resolved' and not has_proof:
            messages.error(request, 'Proof of work is required to resolve a complaint.')
            return redirect('update_complaint', id=complaint.id)
        
        if status:
            complaint.status = status
            
        if proof_of_work:
            complaint.proof_of_work = proof_of_work
            
        complaint.save()
        messages.success(request, f'Complaint #{complaint.id} status updated to {status}.')
        return redirect('officer_dashboard')

    return render(request, 'update_complaint.html', {'complaint': complaint})

def user_dashboard(request):
    if request.user.is_authenticated and request.user.role == 'user':
        user_complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')
        
        context = {
            'total_count': user_complaints.count(),
            'active_count': user_complaints.filter(status__in=['Pending', 'In Progress']).count(),
            'resolved_count': user_complaints.filter(status='Resolved').count(),
            'user_complaints': user_complaints
        }
        return render(request, 'user_dashboard.html', context)
    return redirect('login')


def submit_complaint(request):
    if not (request.user.is_authenticated and request.user.role == 'user'):
        return redirect('login')

    if request.method == 'POST':
        category_id = request.POST.get('category_id')
        title = request.POST.get('title')
        description = request.POST.get('description')
        place = request.POST.get('place')
        evidence = request.FILES.get('evidence')
        
        category = ComplaintCategory.objects.filter(id=category_id).first()
        
        if category and title and description and place:
            Complaint.objects.create(
                user=request.user,
                category=category,
                title=title,
                description=description,
                place=place,
                evidence=evidence
            )
            messages.success(request, 'Your complaint has been successfully submitted.')
            return redirect('user_dashboard')
        else:
            messages.error(request, 'Please fill all required fields correctly.')

    categories = ComplaintCategory.objects.all()
    return render(request, 'submit_complaint.html', {'categories': categories})


def view_complaint_status(request, id):
    if not (request.user.is_authenticated and request.user.role == 'user'):
        return redirect('login')
        
    complaint = Complaint.objects.filter(id=id, user=request.user).first()
    if not complaint:
        messages.error(request, 'Complaint not found.')
        return redirect('user_dashboard')

    return render(request, 'user_view_complaint.html', {'complaint': complaint})


def add_feedback(request, id):
    if not (request.user.is_authenticated and request.user.role == 'user'):
        return redirect('login')
        
    complaint = Complaint.objects.filter(id=id, user=request.user, status='Resolved').first()
    if not complaint:
        messages.error(request, 'Cannot add feedback. Complaint not found or not yet resolved.')
        return redirect('user_dashboard')

    if request.method == 'POST':
        feedback = request.POST.get('feedback')
        if feedback:
            complaint.feedback = feedback
            complaint.save()
            messages.success(request, 'Thank you! Your feedback has been submitted.')
        else:
            messages.error(request, 'Feedback cannot be empty.')
            
    return redirect('view_complaint_status', id=complaint.id)

def profile_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
    return render(request, 'profile.html')

def edit_profile_view(request):
    if not request.user.is_authenticated:
        return redirect('login')
        
    if request.method == 'POST':
        fullname = request.POST.get('fullname')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        profile_img = request.FILES.get('profile')
        
        user = request.user
        
        if fullname:
            user.fullname = fullname
        if phone:
            user.phone = phone
        if address:
            user.address = address
        if profile_img:
            user.profile = profile_img
            
        user.save()
        messages.success(request, 'Profile updated successfully.')
        return redirect('profile')
        
    return render(request, 'edit_profile.html')
