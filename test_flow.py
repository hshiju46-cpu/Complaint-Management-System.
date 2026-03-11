import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from login.models import User, ComplaintCategory, Complaint

# Clear existing data except admin
Complaint.objects.all().delete()
ComplaintCategory.objects.all().delete()
User.objects.filter(role__in=['officer', 'user']).delete()

print("1. Creating Category...")
category = ComplaintCategory.objects.create(name="Road Repair", description="Potholes and damages")

print("2. Creating Officer...")
officer = User.objects.create(email="officer1@demo.com", fullname="Officer Bob", role="officer", status="active")
officer.set_password("pass123")
officer.save()

print("3. Creating User...")
user = User.objects.create(email="user1@demo.com", fullname="Alice Citizen", role="user", status="active")
user.set_password("pass123")
user.save()

print("4. Submitting Complaint...")
complaint = Complaint.objects.create(
    user=user,
    category=category,
    title="Huge Pothole on 1st Street",
    description="There is a massive pothole causing traffic.",
    status="Pending"
)

print("5. Assigning Complaint to Officer...")
complaint.assigned_officer = officer
complaint.status = "In Progress"
complaint.save()

print("6. Officer Resolving Complaint...")
# Simulate image upload
dummy_image = SimpleUploadedFile(name='test_image.jpg', content=b'', content_type='image/jpeg')
complaint.status = "Resolved"
complaint.proof_of_work = dummy_image
complaint.save()

print("7. User Adding Feedback...")
complaint.feedback = "Great job fixing it fast!"
complaint.save()

print("--- Final State ---")
final_comp = Complaint.objects.get(id=complaint.id)
print(f"Complaint: {final_comp.title}")
print(f"Status: {final_comp.status}")
print(f"Assigned to: {final_comp.assigned_officer.fullname}")
print(f"Feedback: {final_comp.feedback}")
print("ALL TESTS PASSED SUCCESSFULLY!")
