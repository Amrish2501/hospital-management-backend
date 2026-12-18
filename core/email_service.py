import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from core.config import settings
from core.logging_config import logger


class EmailService:
    """Email service for sending registration and notification emails"""
    
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_user = settings.SMTP_USER
        self.smtp_password = settings.SMTP_PASSWORD
        self.smtp_from = settings.SMTP_FROM_EMAIL
        self.app_name = settings.APP_NAME
        self.frontend_url = settings.FRONTEND_URL
    
    async def send_registration_email(
        self, 
        to_email: str, 
        full_name: str, 
        role: str,
        password: Optional[str] = None
    ) -> bool:
        """
        Send registration confirmation email
        
        Args:
            to_email: Recipient email address
            full_name: User's full name
            role: User's role (PATIENT, DOCTOR, ADMIN, etc.)
            password: Temporary password (for admin-created accounts)
        """
        try:
            subject = f"Welcome to {self.app_name}"
            
            # Create HTML email content based on role
            if password:
                # For admin-created users (they receive password)
                html_content = self._get_admin_created_user_email(
                    full_name, role, to_email, password
                )
            else:
                # For self-registered patients
                html_content = self._get_patient_registration_email(full_name)
            
            # Send email
            return await self._send_email(to_email, subject, html_content)
            
        except Exception as e:
            logger.error(f"Failed to send registration email to {to_email}: {str(e)}")
            return False
    
    async def send_password_reset_email(
        self, 
        to_email: str, 
        full_name: str, 
        reset_token: str
    ) -> bool:
        """Send password reset email"""
        try:
            subject = f"{self.app_name} - Password Reset Request"
            
            reset_link = f"{self.frontend_url}/reset-password?token={reset_token}"
            
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                              color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                    .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                    .button {{ display: inline-block; padding: 12px 30px; background: #667eea; 
                              color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                    .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
                    .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px; 
                               margin: 15px 0; color: #856404; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🔐 Password Reset Request</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{full_name}</strong>,</p>
                        <p>We received a request to reset your password for your {self.app_name} account.</p>
                        
                        <p>Click the button below to reset your password:</p>
                        
                        <div style="text-align: center;">
                            <a href="{reset_link}" class="button">Reset Password</a>
                        </div>
                        
                        <div class="warning">
                            <strong>⚠️ Security Notice:</strong>
                            <ul>
                                <li>This link will expire in 1 hour</li>
                                <li>If you didn't request this, please ignore this email</li>
                                <li>Never share this link with anyone</li>
                            </ul>
                        </div>
                        
                        <p>If the button doesn't work, copy and paste this link into your browser:</p>
                        <p style="word-break: break-all; color: #667eea;">{reset_link}</p>
                        
                        <hr style="margin: 20px 0; border: none; border-top: 1px solid #ddd;">
                        <p style="color: #666; font-size: 14px;">
                            If you didn't request a password reset, please contact our support team immediately.
                        </p>
                    </div>
                    <div class="footer">
                        <p>© 2024 {self.app_name}. All rights reserved.</p>
                        <p>This is an automated email. Please do not reply.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            return await self._send_email(to_email, subject, html_content)
            
        except Exception as e:
            logger.error(f"Failed to send password reset email to {to_email}: {str(e)}")
            return False
    
    def _get_patient_registration_email(self, full_name: str) -> str:
        """HTML template for patient registration"""
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                          color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; 
                          color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .features {{ background: white; padding: 20px; margin: 20px 0; border-radius: 8px; }}
                .feature {{ margin: 15px 0; padding-left: 25px; }}
                .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Welcome to {self.app_name}!</h1>
                </div>
                <div class="content">
                    <p>Dear <strong>{full_name}</strong>,</p>
                    <p>Thank you for registering with {self.app_name}. Your account has been successfully created!</p>
                    
                    <div class="features">
                        <h3>✨ What you can do now:</h3>
                        <div class="feature">📅 Book appointments with top doctors</div>
                        <div class="feature">🏥 Search hospitals and departments</div>
                        <div class="feature">📋 View your appointment history</div>
                        <div class="feature">👨‍⚕️ Manage your health profile</div>
                    </div>
                    
                    <div style="text-align: center;">
                        <a href="{self.frontend_url}/login" class="button">Login to Your Account</a>
                    </div>
                    
                    <hr style="margin: 20px 0; border: none; border-top: 1px solid #ddd;">
                    <p style="color: #666; font-size: 14px;">
                        Need help? Contact our support team or visit our help center.
                    </p>
                </div>
                <div class="footer">
                    <p>© 2024 {self.app_name}. All rights reserved.</p>
                    <p>This is an automated email. Please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    def _get_admin_created_user_email(
        self, 
        full_name: str, 
        role: str, 
        email: str, 
        password: str
    ) -> str:
        """HTML template for admin-created users (doctors, admins, etc.)"""
        role_display = role.replace('_', ' ').title()
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                          color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; padding: 12px 30px; background: #667eea; 
                          color: white; text-decoration: none; border-radius: 5px; margin: 20px 0; }}
                .credentials {{ background: white; padding: 20px; margin: 20px 0; 
                               border-radius: 8px; border: 2px solid #667eea; }}
                .credential-item {{ margin: 10px 0; font-size: 16px; }}
                .credential-label {{ color: #666; font-weight: bold; }}
                .credential-value {{ color: #667eea; font-family: monospace; }}
                .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px; 
                           margin: 15px 0; color: #856404; }}
                .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎉 Welcome to {self.app_name}!</h1>
                    <p style="margin: 0; font-size: 18px;">Your account has been created</p>
                </div>
                <div class="content">
                    <p>Dear <strong>{full_name}</strong>,</p>
                    <p>An account has been created for you in the {self.app_name} as a <strong>{role_display}</strong>.</p>
                    
                    <div class="credentials">
                        <h3 style="margin-top: 0; color: #667eea;">🔐 Your Login Credentials</h3>
                        <div class="credential-item">
                            <span class="credential-label">Email:</span> 
                            <span class="credential-value">{email}</span>
                        </div>
                        <div class="credential-item">
                            <span class="credential-label">Temporary Password:</span> 
                            <span class="credential-value">{password}</span>
                        </div>
                    </div>
                    
                    <div class="warning">
                        <strong>🔒 Important Security Steps:</strong>
                        <ol style="margin: 10px 0;">
                            <li>Login using the credentials above</li>
                            <li>Change your password immediately after first login</li>
                            <li>Do not share your password with anyone</li>
                        </ol>
                    </div>
                    
                    <div style="text-align: center;">
                        <a href="{self.frontend_url}/login" class="button">Login Now</a>
                    </div>
                    
                    <hr style="margin: 20px 0; border: none; border-top: 1px solid #ddd;">
                    <p style="color: #666; font-size: 14px;">
                        If you have any questions or need assistance, please contact your administrator.
                    </p>
                </div>
                <div class="footer">
                    <p>© 2024 {self.app_name}. All rights reserved.</p>
                    <p>This is an automated email. Please do not reply.</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    async def _send_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """
        Send email using SMTP
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email body
        
        Returns:
            bool: True if email sent successfully, False otherwise
        """
        # Check if SMTP is configured
        if not all([self.smtp_host, self.smtp_user, self.smtp_password]):
            logger.warning("SMTP not configured. Email not sent.")
            logger.info(f"Would send email to {to_email}: {subject}")
            return False
        
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = subject
            message["From"] = self.smtp_from or self.smtp_user
            message["To"] = to_email
            
            # Attach HTML content
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)
            
            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()  # Secure the connection
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(message)
            
            logger.info(f"Email sent successfully to {to_email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {str(e)}")
            return False


# Singleton instance
email_service = EmailService()
