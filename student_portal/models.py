from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models


class CustomUserManager(BaseUserManager):
    def create_user(self, email, full_name, password=None, role='student'):
        if not email:
            raise ValueError('Email required')
        email = self.normalize_email(email)
        user = self.model(email=email, full_name=full_name, role=role)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, full_name, password=None):
        user = self.create_user(email, full_name, password, role='admin')
        user.is_staff = True
        user.is_superuser = True
        user.save(using=self._db)
        return user


class CustomUser(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = (('student', 'Student'), ('mentor', 'Mentor'), ('admin', 'Admin'))
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['full_name']
    objects = CustomUserManager()

    def __str__(self):
        return f"{self.full_name} ({self.role})"


class Feedback(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='feedbacks')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback by {self.student.full_name}"


class Application(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer Not to Say'),
    )
    QUALIFICATION_CHOICES = (
        ('', 'Select Qualification'),
        ('class10', 'Class 10 Pass'),
        ('class12', 'Class 12 Pass'),
        ('iti', 'ITI Certificate'),
        ('diploma', 'Diploma'),
        ('btech', 'B.Tech / B.E.'),
        ('bsc', 'B.Sc'),
        ('bcom', 'B.Com'),
        ('ba', 'B.A.'),
        ('bca', 'BCA / BBA'),
        ('graduate', 'Graduate (Any Stream)'),
        ('postgraduate', 'Post Graduate'),
        ('phd', 'Ph.D.'),
    )
    AVAILABILITY_CHOICES = (
        ('immediately', 'Immediately'),
        ('within_2_weeks', 'Within 2 Weeks'),
        ('within_1_month', 'Within 1 Month'),
        ('after_1_month', 'After 1 Month'),
        ('negotiable', 'Negotiable'),
    )

    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='applications')
    internship = models.ForeignKey('mentor_portal.Internship', on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    mentor_feedback = models.TextField(blank=True, null=True)
    status_message = models.TextField(blank=True, null=True)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # ── Personal Details ──────────────────────────────────────────
    phone_number = models.CharField(max_length=15, blank=True, help_text='Contact number')
    date_of_birth = models.DateField(null=True, blank=True, help_text='Date of Birth')
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True)
    current_address = models.TextField(blank=True, help_text='Current residential address')
    linkedin_url = models.URLField(blank=True, help_text='LinkedIn profile URL')
    portfolio_url = models.URLField(blank=True, help_text='Portfolio / Website URL')

    # ── Education Details ────────────────────────────────────────
    qualification = models.CharField(max_length=30, choices=QUALIFICATION_CHOICES, blank=True)
    institution_name = models.CharField(max_length=255, blank=True, help_text='College / University / Institute name')
    course_name = models.CharField(max_length=255, blank=True, help_text='Course / Branch / Stream')
    passing_year = models.PositiveIntegerField(null=True, blank=True, help_text='Year of passing / Expected year')
    cgpa_percentage = models.CharField(max_length=10, blank=True, help_text='CGPA or Percentage (e.g. 8.5 or 85%)')

    # ── Experience & Skills ─────────────────────────────────────
    total_experience = models.CharField(max_length=50, blank=True, help_text='Years of experience (e.g. Fresher, 1 Year, 2 Years)')
    skills = models.TextField(blank=True, help_text='Comma-separated skills (e.g. Python, Excel, Communication)')
    certifications = models.TextField(blank=True, help_text='Any certifications or training completed')
    projects = models.TextField(blank=True, help_text='Brief description of relevant projects')

    # ── Application Preferences ──────────────────────────────────
    cover_letter = models.TextField(blank=True, help_text='Why are you interested in this internship?')
    availability = models.CharField(max_length=30, choices=AVAILABILITY_CHOICES, blank=True)
    preferred_start_date = models.DateField(null=True, blank=True, help_text='Preferred start date')
    preferred_mode = models.CharField(max_length=20, blank=True, help_text='Preferred work mode (Remote / Onsite / Hybrid)')
    languages_known = models.CharField(max_length=255, blank=True, help_text='Languages known (e.g. English, Hindi, Spanish)')
    emergency_contact = models.CharField(max_length=15, blank=True, help_text='Emergency contact number')
    resume = models.FileField(upload_to='applications/resumes/', blank=True, null=True, help_text='Upload your resume (PDF, DOC, DOCX)')

    class Meta:
        unique_together = ('student', 'internship')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.student.full_name} → {self.internship.title} [{self.status}]"

    def get_skills_list(self):
        return [s.strip() for s in self.skills.split(',') if s.strip()]



class PredictionResult(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='predictions')
    resume_filename = models.CharField(max_length=255)
    predicted_category = models.CharField(max_length=150)
    confidence_score = models.FloatField(null=True, blank=True)
    top_categories = models.JSONField(default=list)
    top_jobs = models.JSONField(default=list)
    matched_internships = models.JSONField(default=list)
    words_extracted = models.PositiveIntegerField(default=0)
    raw_text_preview = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.student.full_name} — {self.predicted_category} ({self.created_at.date()})"




from django.db import models
from student_portal.models import CustomUser


class Message(models.Model):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='received_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.sender.full_name} → {self.receiver.full_name}: {self.content[:40]}"

    @classmethod
    def get_conversation(cls, user1, user2):
        return cls.objects.filter(
            models.Q(sender=user1, receiver=user2) |
            models.Q(sender=user2, receiver=user1)
        ).order_by('created_at')

    @classmethod
    def unread_count(cls, receiver, sender):
        return cls.objects.filter(sender=sender, receiver=receiver, is_read=False).count()

    @classmethod
    def mark_as_read(cls, receiver, sender):
        cls.objects.filter(sender=sender, receiver=receiver, is_read=False).update(is_read=True)

from django.db import models
from student_portal.models import CustomUser


class ChatSession(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='chat_sessions')
    started_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"Session — {self.student.full_name} ({self.started_at.strftime('%d %b %Y %H:%M')})"

    def get_history_for_llm(self, limit=20):
        """Return last N messages in Groq/OpenAI format."""
        messages = self.messages.order_by('-created_at')[:limit]
        history = []
        for msg in reversed(messages):
            history.append({"role": msg.role, "content": msg.content})
        return history


class ChatMessage(models.Model):
    ROLE_CHOICES = (
        ('user', 'User'),
        ('assistant', 'Assistant'),
    )
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    tokens_used = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"[{self.role.upper()}] {self.content[:60]}"
