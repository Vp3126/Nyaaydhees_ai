"""
Email Service for sending notifications
Supports approval, rejection, and password reset emails
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config


class EmailService:
    """Service for sending emails to users"""
    
    def __init__(self):
        """Initialize email service with SMTP configuration"""
        self.smtp_host = Config.EMAIL_CONFIG.get('SMTP_HOST', 'smtp.gmail.com')
        self.smtp_port = Config.EMAIL_CONFIG.get('SMTP_PORT', 587)
        self.smtp_user = Config.EMAIL_CONFIG.get('SMTP_USER')
        self.smtp_password = Config.EMAIL_CONFIG.get('SMTP_PASSWORD')
        self.from_email = Config.EMAIL_CONFIG.get('FROM_EMAIL', 'noreply@caseharmony.com')
        self.from_name = Config.EMAIL_CONFIG.get('FROM_NAME', 'Case Harmony')
    
    def send_email(self, to_email, subject, html_content):
        """Send HTML email"""
        print("\n" + "="*60)
        print("EMAIL SERVICE - ATTEMPTING TO SEND EMAIL")
        print("="*60)
        print(f"To: {to_email}")
        print(f"Subject: {subject}")
        print(f"SMTP Host: {self.smtp_host}")
        print(f"SMTP Port: {self.smtp_port}")
        print(f"SMTP User: {self.smtp_user}")
        print(f"From: {self.from_email}")
        print("="*60)
        
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.from_name} <{self.from_email}>"
            msg['To'] = to_email
            
            # Attach HTML content
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)
            
            # Send email
            print("Connecting to SMTP server...")
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                print("Starting TLS...")
                server.starttls()
                if self.smtp_user and self.smtp_password:
                    print("Logging in...")
                    server.login(self.smtp_user, self.smtp_password)
                print("Sending message...")
                server.send_message(msg)
            
            print(f"[SUCCESS] Email sent to {to_email}: {subject}")
            print("="*60 + "\n")
            return True
            
        except Exception as e:
            print(f"[ERROR] Email failed to {to_email}: {str(e)}")
            print(f"Error type: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            print("="*60 + "\n")
            return False
    
    def send_approval_email(self, user_data, approved_by_name):
        """Send approval notification email"""
        subject = "Account Approved - Case Harmony"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .info-box {{ background: white; padding: 20px; margin: 20px 0; border-left: 4px solid #667eea; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Account Approved!</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{user_data.get('name')}</strong>,</p>
                    
                    <p>Congratulations! Your account has been approved and you can now access the Case Harmony platform.</p>
                    
                    <div class="info-box">
                        <p><strong>Account Details:</strong></p>
                        <p>📧 Email: {user_data.get('email')}</p>
                        <p>👤 Role: {user_data.get('role').title()}</p>
                        <p>🏛️ Court: {user_data.get('court_name', 'N/A')}</p>
                        <p>✅ Approved By: {approved_by_name}</p>
                    </div>
                    
                    <p>You can now login to your account:</p>
                    <a href="http://localhost:8080/login" class="button">Login to Case Harmony</a>
                    
                    <p>If you have any questions, please contact your administrator.</p>
                    
                    <p>Best regards,<br><strong>Case Harmony Team</strong></p>
                </div>
                <div class="footer">
                    <p>This is an automated email. Please do not reply.</p>
                    <p>&copy; 2024 Case Harmony - NyaayDheesAI. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(user_data.get('email'), subject, html_content)
    
    def send_rejection_email(self, user_data, rejected_by_name, reason):
        """Send rejection notification email with reason"""
        subject = "Account Registration Update - Case Harmony"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .info-box {{ background: white; padding: 20px; margin: 20px 0; border-left: 4px solid #f5576c; }}
                .reason-box {{ background: #fff3cd; padding: 15px; margin: 20px 0; border-left: 4px solid #ffc107; border-radius: 5px; }}
                .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>Account Registration Update</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{user_data.get('name')}</strong>,</p>
                    
                    <p>We regret to inform you that your account registration for Case Harmony has been declined.</p>
                    
                    <div class="reason-box">
                        <p><strong>📝 Reason for Rejection:</strong></p>
                        <p>{reason}</p>
                    </div>
                    
                    <div class="info-box">
                        <p><strong>Registration Details:</strong></p>
                        <p>📧 Email: {user_data.get('email')}</p>
                        <p>👤 Role: {user_data.get('role').title()}</p>
                        <p>❌ Rejected By: {rejected_by_name}</p>
                    </div>
                    
                    <p>If you believe this is an error or would like to discuss this decision, please contact the administrator who reviewed your application.</p>
                    
                    <p>You may also submit a new registration request after addressing the concerns mentioned above.</p>
                    
                    <p>Best regards,<br><strong>Case Harmony Team</strong></p>
                </div>
                <div class="footer">
                    <p>This is an automated email. Please do not reply.</p>
                    <p>&copy; 2024 Case Harmony - NyaayDheesAI. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(user_data.get('email'), subject, html_content)
    
    def send_password_reset_email(self, user_email, user_name, reset_token):
        """Send password reset email"""
        subject = "Password Reset Request - Case Harmony"
        reset_link = f"http://localhost:8080/reset-password?token={reset_token}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .warning {{ background: #fff3cd; padding: 15px; margin: 20px 0; border-left: 4px solid #ffc107; border-radius: 5px; }}
                .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔐 Password Reset Request</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{user_name}</strong>,</p>
                    
                    <p>We received a request to reset your password for your Case Harmony account.</p>
                    
                    <p>Click the button below to reset your password:</p>
                    <a href="{reset_link}" class="button">Reset Password</a>
                    
                    <div class="warning">
                        <p><strong>⚠️ Security Notice:</strong></p>
                        <p>This link will expire in 1 hour. If you didn't request this password reset, please ignore this email.</p>
                    </div>
                    
                    <p>Best regards,<br><strong>Case Harmony Team</strong></p>
                </div>
                <div class="footer">
                    <p>This is an automated email. Please do not reply.</p>
                    <p>&copy; 2024 Case Harmony - NyaayDheesAI. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return self.send_email(user_email, subject, html_content)


# Global email service instance
email_service = None

def get_email_service():
    """Get or create email service instance"""
    global email_service
    if email_service is None:
        email_service = EmailService()
    return email_service
