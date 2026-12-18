# 🏥 Hospital Management System - Backend

FastAPI backend for Hospital Management and Doctor Appointment Booking Platform.

---

## 🚀 Quick Start

### Local Development

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

3. **Run the server:**
   ```bash
   uvicorn app:app --reload
   ```

4. **Access API:**
   - API: http://localhost:8000
   - Docs: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

---

## 📦 Vercel Deployment

### Option 1: GitHub → Vercel (Recommended)

1. **Push to GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```

2. **Deploy on Vercel:**
   - Go to [vercel.com](https://vercel.com)
   - Import your repository
   - Configure environment variables (see below)
   - Deploy!

### Option 2: Vercel CLI

```bash
npm install -g vercel
vercel login
vercel --prod
```

---

## 🔧 Environment Variables

Configure these in Vercel Dashboard (Project → Settings → Environment Variables):

### Required:
```env
# Database
MONGODB_URL=mongodb+srv://user:password@cluster.mongodb.net/
DATABASE_NAME=hospital_management

# JWT
JWT_SECRET=your-secure-secret-key-minimum-32-characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
FRONTEND_URL=https://your-frontend.vercel.app

# Email (for registration & notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=Hospital Management <your-email@gmail.com>
```

### Optional:
```env
APP_NAME=Hospital Management System
ENVIRONMENT=production
DEBUG=false
MAX_UPLOAD_SIZE_MB=10
ALLOWED_EXTENSIONS=pdf,jpg,jpeg,png,doc,docx
```

---

## 📧 Email Setup

The system sends automated emails for:
- Patient registration (welcome email)
- Admin-created users (credentials email)
- Password reset requests

**Quick Setup:**
1. See `QUICK_START_EMAIL.md` for 5-minute setup
2. Run `python test_email.py` to test configuration
3. For production, use SendGrid or AWS SES

**Documentation:**
- `QUICK_START_EMAIL.md` - Quick setup guide
- `EMAIL_SETUP.md` - Detailed setup guide
- `EMAIL_FEATURES.md` - Technical documentation

---

## 🏗️ Project Structure

```
backend/
├── app.py                  # Main FastAPI application
├── requirements.txt        # Python dependencies
├── vercel.json            # Vercel configuration
├── .env.example           # Environment variables template
├── core/                  # Core functionality
│   ├── config.py         # Configuration settings
│   ├── database.py       # MongoDB connection
│   ├── security.py       # JWT & password hashing
│   ├── permissions.py    # Role-based access control
│   ├── email_service.py  # Email functionality
│   └── ...
├── modules/              # Feature modules
│   ├── auth/            # Authentication & users
│   ├── hospitals/       # Hospital management
│   ├── departments/     # Department management
│   ├── doctors/         # Doctor management
│   └── appointments/    # Appointment booking
└── common/              # Shared utilities
    ├── exceptions.py    # Custom exceptions
    ├── response.py      # API responses
    └── ...
```

---

## 🔐 Roles & Permissions

| Role | Can Create | Permissions |
|------|-----------|-------------|
| **DIRECTOR** | SUPER_ADMIN | Full system access |
| **SUPER_ADMIN** | ADMIN, DOCTOR | Manage hospital users |
| **ADMIN** | DOCTOR | Manage doctors & appointments |
| **DOCTOR** | - | View & manage own appointments |
| **PATIENT** | - | Book & view appointments |

---

## 📡 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Patient registration
- `POST /api/v1/auth/login` - Login (all roles)
- `POST /api/v1/auth/refresh` - Refresh token
- `POST /api/v1/auth/logout` - Logout
- `GET /api/v1/auth/me` - Current user info
- `POST /api/v1/auth/change-password` - Change password
- `POST /api/v1/auth/forgot-password` - Request password reset
- `POST /api/v1/auth/reset-password` - Reset password

### Hospitals
- `GET /api/v1/hospitals` - List hospitals
- `POST /api/v1/hospitals` - Create hospital (DIRECTOR)
- `GET /api/v1/hospitals/{id}` - Get hospital
- `PUT /api/v1/hospitals/{id}` - Update hospital
- `DELETE /api/v1/hospitals/{id}` - Delete hospital

### Departments
- `GET /api/v1/departments` - List departments
- `POST /api/v1/departments` - Create department
- `GET /api/v1/departments/{id}` - Get department
- `PUT /api/v1/departments/{id}` - Update department
- `DELETE /api/v1/departments/{id}` - Delete department

### Doctors
- `GET /api/v1/doctors` - List doctors
- `GET /api/v1/doctors/{id}` - Get doctor
- `PUT /api/v1/doctors/{id}` - Update doctor
- `DELETE /api/v1/doctors/{id}` - Delete doctor

### Appointments
- `GET /api/v1/appointments` - List appointments
- `POST /api/v1/appointments` - Create appointment
- `GET /api/v1/appointments/{id}` - Get appointment
- `PUT /api/v1/appointments/{id}/status` - Update status
- `DELETE /api/v1/appointments/{id}` - Cancel appointment

---

## 🧪 Testing

### Test Email Configuration
```bash
python test_email.py
```

### API Testing
Use the interactive docs at http://localhost:8000/docs

---

## 🛠️ Tech Stack

- **Framework:** FastAPI 0.109.0
- **Database:** MongoDB (Motor async driver)
- **Authentication:** JWT (python-jose)
- **Password Hashing:** Argon2 (passlib)
- **Email:** SMTP (built-in smtplib)
- **Deployment:** Vercel Serverless

---

## 📝 Notes

- `.env` file is gitignored - never commit credentials
- `venv/` and `__pycache__/` are excluded from git
- For production, use MongoDB Atlas (not local MongoDB)
- For production email, use SendGrid or AWS SES (not Gmail)

---

## 🆘 Support

**Documentation:**
- API Docs: `/docs` endpoint
- Email Setup: `EMAIL_SETUP.md`
- Quick Start: `QUICK_START_EMAIL.md`

**Common Issues:**
- **SMTP errors:** Check `EMAIL_SETUP.md` → Troubleshooting
- **JWT errors:** Ensure `JWT_SECRET` is set and 32+ characters
- **Database errors:** Verify MongoDB connection string
- **CORS errors:** Add frontend URL to `FRONTEND_URL` env variable

---

## 📄 License

© 2024 Hospital Management System. All rights reserved.
