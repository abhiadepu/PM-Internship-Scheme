from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


def send_application_status_email(application):
    """
    Send email notification to student when mentor approves or rejects their application.
    """
    student = application.student
    internship = application.internship
    mentor = internship.mentor

    if application.status == 'pending':
        return  # No email for pending status

    status_label = 'Approved' if application.status == 'approved' else 'Rejected'
    status_icon = '🎉' if application.status == 'approved' else '😔'
    status_color = '#138808' if application.status == 'approved' else '#dc2626'

    subject = f'Application {status_label} — {internship.title} at {internship.company_name}'

    # Build email body
    body = f"""
{'='*60}
{status_icon}  PM INTERNSHIP SCHEME — APPLICATION UPDATE
{'='*60}

Dear {student.full_name},

Your application for the internship position has been {status_label.lower()}!

{'='*60}
INTERNSHIP DETAILS
{'='*60}
Position      : {internship.title}
Company       : {internship.company_name}
Location      : {internship.location}
Mode          : {internship.get_mode_display()}
Duration      : {internship.get_duration_display()}
Stipend       : ₹{internship.stipend_amount}/month
Mentor        : {mentor.full_name}

{'='*60}
STATUS MESSAGE FROM MENTOR
{'='*60}
{application.status_message or 'No message provided.'}

"""

    if application.mentor_feedback:
        body += f"""
{'='*60}
ADDITIONAL FEEDBACK FROM MENTOR
{'='*60}
{application.mentor_feedback}
"""

    body += f"""
{'='*60}
WHAT'S NEXT?
{'='*60}
"""

    if application.status == 'approved':
        body += f"""
✅ Congratulations on your approval!

Please take note of the following:
1. Reach out to your mentor ({mentor.email}) for further instructions.
2. Report at the specified location on your agreed start date.
3. Carry all original documents and a copy of this email.
4. Review the internship responsibilities and perks listed in the portal.

Log in to your student portal to view full details:
{getattr(settings, 'BASE_URL', 'http://localhost:8000')}/student/login/

We wish you a great learning experience!
"""
    else:
        body += f"""
We regret to inform you that your application was not selected this time.

Don't be discouraged! Here are your options:
1. Browse other available internships on the portal.
2. Keep improving your skills and apply again.
3. Connect with mentors for guidance.

Explore more opportunities:
{getattr(settings, 'BASE_URL', 'http://localhost:8000')}/student/login/

Keep applying — the right opportunity is waiting for you!
"""

    body += f"""
{'='*60}
Warm regards,
PM Internship Scheme Team
Ministry of Corporate Affairs
Portal: {getattr(settings, 'BASE_URL', 'http://localhost:8000')}
{'='*60}

This is an automated message. Please do not reply directly to this email.
For queries, contact your mentor or visit the student portal.
"""

    try:
        send_mail(
            subject=subject,
            message=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[student.email],
            fail_silently=False,
        )
        logger.info(
            f"Application status email sent to {student.email} "
            f"for {internship.title} — Status: {status_label}"
        )
    except Exception as e:
        logger.error(
            f"Failed to send application status email to {student.email}: {e}"
        )
