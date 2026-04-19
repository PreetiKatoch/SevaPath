"""Email Service for sending notifications"""
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from src.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    """
    Service for sending email notifications
    """
    
    def __init__(self):
        """Initialize email service with SMTP configuration"""
        self.smtp_host = settings.smtp_host
        self.smtp_port = settings.smtp_port
        self.smtp_user = settings.smtp_user
        self.smtp_password = settings.smtp_password
        self.from_email = settings.smtp_user or "noreply@sevapath.com"
    
    def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html_body: Optional[str] = None
    ) -> bool:
        """
        Send an email
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text email body
            html_body: Optional HTML email body
        
        Returns:
            True if email sent successfully, False otherwise
        """
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = self.from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Attach plain text
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach HTML if provided
            if html_body:
                msg.attach(MIMEText(html_body, 'html'))
            
            # Send email
            if self.smtp_user and self.smtp_password:
                with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                    server.starttls()
                    server.login(self.smtp_user, self.smtp_password)
                    server.send_message(msg)
                
                logger.info(f"Email sent successfully to {to_email}")
                return True
            else:
                # If SMTP not configured, just log the email
                logger.warning(
                    f"SMTP not configured. Email would be sent to {to_email}:\n"
                    f"Subject: {subject}\n"
                    f"Body: {body}"
                )
                return True
        
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False
    
    def send_ngo_approval_email(self, ngo_email: str, ngo_name: str) -> bool:
        """
        Send NGO approval notification email
        
        Args:
            ngo_email: NGO email address
            ngo_name: NGO name
        
        Returns:
            True if email sent successfully
        """
        subject = "NGO Application Approved - SevaPath"
        
        body = f"""Dear {ngo_name},

Congratulations! Your NGO application has been approved by SevaPath.

You can now:
- Log in to your NGO portal
- View and manage donations
- Mark donations as fulfilled
- Update your profile

Thank you for partnering with SevaPath to make a difference.

Best regards,
SevaPath Team
"""
        
        html_body = f"""
<html>
<body>
    <h2>NGO Application Approved</h2>
    <p>Dear {ngo_name},</p>
    <p>Congratulations! Your NGO application has been approved by SevaPath.</p>
    <p>You can now:</p>
    <ul>
        <li>Log in to your NGO portal</li>
        <li>View and manage donations</li>
        <li>Mark donations as fulfilled</li>
        <li>Update your profile</li>
    </ul>
    <p>Thank you for partnering with SevaPath to make a difference.</p>
    <p>Best regards,<br>SevaPath Team</p>
</body>
</html>
"""
        
        return self.send_email(ngo_email, subject, body, html_body)
    
    def send_ngo_rejection_email(
        self,
        ngo_email: str,
        ngo_name: str,
        reason: str
    ) -> bool:
        """
        Send NGO rejection notification email
        
        Args:
            ngo_email: NGO email address
            ngo_name: NGO name
            reason: Rejection reason
        
        Returns:
            True if email sent successfully
        """
        subject = "NGO Application Status - SevaPath"
        
        body = f"""Dear {ngo_name},

Thank you for your interest in partnering with SevaPath.

After careful review, we regret to inform you that your NGO application has not been approved at this time.

Reason: {reason}

If you believe this decision was made in error or would like to reapply in the future, please contact our support team.

Best regards,
SevaPath Team
"""
        
        html_body = f"""
<html>
<body>
    <h2>NGO Application Status</h2>
    <p>Dear {ngo_name},</p>
    <p>Thank you for your interest in partnering with SevaPath.</p>
    <p>After careful review, we regret to inform you that your NGO application has not been approved at this time.</p>
    <p><strong>Reason:</strong> {reason}</p>
    <p>If you believe this decision was made in error or would like to reapply in the future, please contact our support team.</p>
    <p>Best regards,<br>SevaPath Team</p>
</body>
</html>
"""
        
        return self.send_email(ngo_email, subject, body, html_body)

    def send_kyc_verified_email(self, ngo_email: str, ngo_name: str) -> bool:
        """
        Send KYC verification notification email
        
        Args:
            ngo_email: NGO email address
            ngo_name: NGO name
        
        Returns:
            True if email sent successfully
        """
        subject = "KYC Verification Successful - SevaPath"
        
        body = f"""Dear {ngo_name},

Your KYC verification has been successfully completed by SevaPath.

Your KYC status is now: Verified
KYC Expiry Date: 1 year from today

You will receive a reminder 30 days before your KYC expires. Please ensure you renew your KYC before the expiry date to continue receiving donations.

Thank you for partnering with SevaPath.

Best regards,
SevaPath Team
"""
        
        html_body = f"""
<html>
<body>
    <h2>KYC Verification Successful</h2>
    <p>Dear {ngo_name},</p>
    <p>Your KYC verification has been successfully completed by SevaPath.</p>
    <p><strong>Your KYC status is now:</strong> Verified</p>
    <p><strong>KYC Expiry Date:</strong> 1 year from today</p>
    <p>You will receive a reminder 30 days before your KYC expires. Please ensure you renew your KYC before the expiry date to continue receiving donations.</p>
    <p>Thank you for partnering with SevaPath.</p>
    <p>Best regards,<br>SevaPath Team</p>
</body>
</html>
"""
        
        return self.send_email(ngo_email, subject, body, html_body)
    
    def send_kyc_expiry_reminder_email(
        self,
        ngo_email: str,
        ngo_name: str,
        days_until_expiry: int
    ) -> bool:
        """
        Send KYC expiry reminder email
        
        Args:
            ngo_email: NGO email address
            ngo_name: NGO name
            days_until_expiry: Number of days until KYC expires
        
        Returns:
            True if email sent successfully
        """
        subject = f"KYC Expiry Reminder - {days_until_expiry} Days Remaining - SevaPath"
        
        body = f"""Dear {ngo_name},

This is a reminder that your KYC verification will expire in {days_until_expiry} days.

To continue receiving donations through SevaPath, please renew your KYC before the expiry date.

If you have any questions or need assistance with the renewal process, please contact our support team.

Best regards,
SevaPath Team
"""
        
        html_body = f"""
<html>
<body>
    <h2>KYC Expiry Reminder</h2>
    <p>Dear {ngo_name},</p>
    <p>This is a reminder that your KYC verification will expire in <strong>{days_until_expiry} days</strong>.</p>
    <p>To continue receiving donations through SevaPath, please renew your KYC before the expiry date.</p>
    <p>If you have any questions or need assistance with the renewal process, please contact our support team.</p>
    <p>Best regards,<br>SevaPath Team</p>
</body>
</html>
"""
        
        return self.send_email(ngo_email, subject, body, html_body)
    
    def send_kyc_expired_email(self, ngo_email: str, ngo_name: str) -> bool:
        """
        Send KYC expired notification email
        
        Args:
            ngo_email: NGO email address
            ngo_name: NGO name
        
        Returns:
            True if email sent successfully
        """
        subject = "KYC Expired - Action Required - SevaPath"
        
        body = f"""Dear {ngo_name},

Your KYC verification has expired.

Your NGO will not be able to receive new donations until your KYC is renewed and verified by our admin team.

Please contact our support team immediately to renew your KYC.

Best regards,
SevaPath Team
"""
        
        html_body = f"""
<html>
<body>
    <h2>KYC Expired - Action Required</h2>
    <p>Dear {ngo_name},</p>
    <p><strong>Your KYC verification has expired.</strong></p>
    <p>Your NGO will not be able to receive new donations until your KYC is renewed and verified by our admin team.</p>
    <p>Please contact our support team immediately to renew your KYC.</p>
    <p>Best regards,<br>SevaPath Team</p>
</body>
</html>
"""
        
        return self.send_email(ngo_email, subject, body, html_body)
