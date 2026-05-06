# 🔐 Security Guide

## Critical Security Fixes (May 2026)

### ⚠️ VULNERABILITY #1: Broken Authentication [FIXED]

**What was wrong:**
- Admin status was stored in browser `localStorage` 
- A user could simply open DevTools and type: `localStorage.setItem('isAdmin', 'true')`
- Server had NO validation - anyone could access `/api/dashboard/admin`
- **This was the most critical vulnerability in the codebase**

**How it's fixed:**
- ✅ Switched to **server-side Flask sessions** 
- ✅ Session data is cryptographically signed and stored server-side
- ✅ Browser cannot forge or tamper with session tokens
- ✅ Added `@admin_required` decorator that validates in the server
- ✅ All protected routes now check the server session before granting access

### ⚠️ VULNERABILITY #2: Missing Dependencies [FIXED]

**What was wrong:**
- `backend/requirements.txt` was empty
- Project was completely non-reproducible
- Nobody could install and run the application

**How it's fixed:**
- ✅ Added complete `requirements.txt` with all 25+ dependencies
- ✅ Pinned versions to ensure reproducibility
- ✅ Now users can install with: `pip install -r backend/requirements.txt`

---

## 🔑 Authentication System (Fixed Design)

### How It Works (Secure Flow)

```
1. USER SIGNUP
   ┌─────────────────────┐
   │ POST /api/signup    │
   │ {username, password}│
   └──────────┬──────────┘
              │
              ▼
   ┌─────────────────────────────────┐
   │ Server validates inputs         │
   │ Hashes password with Werkzeug   │
   │ Stores in database              │
   └─────────────────────────────────┘

2. USER LOGIN
   ┌─────────────────────┐
   │ POST /api/login     │
   │ {username, password}│
   └──────────┬──────────┘
              │
              ▼
   ┌──────────────────────────────────────┐
   │ Server validates credentials        │
   │ Creates Flask SESSION (server-side) │
   │ Session ID sent as HTTP-only cookie │
   └───────┬──────────────────────────────┘
           │
           ▼ (Browser receives secure cookie)
   ┌──────────────────────────────────┐
   │ Response: {success: true}        │
   │ + Secure HttpOnly session cookie │
   └──────────────────────────────────┘

3. PROTECTED ROUTE ACCESS
   ┌──────────────────────────────┐
   │ GET /api/dashboard/admin     │
   │ + Session cookie (automatic) │
   └───────────┬──────────────────┘
               │
               ▼
   ┌─────────────────────────────────────────┐
   │ @admin_required decorator:              │
   │ 1. Check session['user_id'] exists      │
   │ 2. Fetch user from database             │
   │ 3. Verify user.is_admin == True         │
   │ 4. Only then grant access               │
   └─────────────────────────────────────────┘
               │
        ✅ Admin? → Grant access
        ❌ Not admin? → Return 403 Forbidden
```

### Code Example: How Sessions Are Validated

```python
# backend/utils/auth_decorators.py
@admin_required
def protected_route():
    """Only accessible if user is logged in AND is_admin"""
    user_id = session.get('user_id')  # ✅ Server checks session
    user = User.query.get(user_id)    # ✅ Verify in database
    if not user.is_admin:              # ✅ Check is_admin flag
        return 403 Forbidden
```

**Browser cannot forge this because:**
- Session is signed with `SECRET_KEY`
- Stored server-side, not in browser
- Cookie is `HttpOnly` (JavaScript cannot access it)
- Signature verified on every request

---

## 🚀 Getting Started (Secure Setup)

### 1. Generate a Secure Secret Key

```bash
# Generate a cryptographically secure random key
python -c "import secrets; print(secrets.token_hex(32))"

# Output: 3f5d8c2a9b1e7f4c8a6b3d2e9f1a5c7b8d6e4f2a9b1c3d5e7f8a9b2c4d6e8f
```

### 2. Update `.env` file

```bash
# Copy template
cp .env.example .env

# Edit .env and add:
SECRET_KEY=3f5d8c2a9b1e7f4c8a6b3d2e9f1a5c7b8d6e4f2a9b1c3d5e7f8a9b2c4d6e8f
ROBOFLOW_API_KEY=your_actual_key_here
FLASK_ENV=development
```

### 3. Install Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Initialize Database

```bash
cd backend
python init_db.py
```

### 5. Run the App

```bash
flask run
```

---

## 🔒 Session Security Settings

The app now uses industry-standard session security:

| Setting | Value | Why |
|---------|-------|-----|
| `SESSION_COOKIE_SECURE` | `True` (prod only) | Cookies only sent over HTTPS |
| `SESSION_COOKIE_HTTPONLY` | `True` | JavaScript cannot access cookies |
| `SESSION_COOKIE_SAMESITE` | `Lax` | Prevents CSRF attacks |
| `SECRET_KEY` | Random 64-char hex | Prevents session forgery |
| `PERMANENT_SESSION_LIFETIME` | 86400 (24 hours) | Sessions expire automatically |

---

## 🛡️ Routes Protected by Auth Decorators

### Admin-Only Routes

These routes **require** `@admin_required` and cannot be accessed by regular users:

- `POST /api/dashboard/delete/<case_id>` - Delete a case
- `POST /api/dashboard/delete_all` - Delete all cases  
- `GET /api/dashboard/admin` - View admin dashboard

### Login-Required Routes

These routes **require** `@login_required`:

- `GET /api/dashboard/<case_id>` - View case (users can only see their own)

### Public Routes

No authentication needed:

- `POST /api/signup` - Register new user
- `POST /api/login` - Login user
- `POST /api/logout` - Logout user
- `GET /api/me` - Get current user info

---

## ❌ What NOT to Do

### ❌ NEVER

```javascript
// ❌ BAD: Don't trust localStorage for auth
localStorage.setItem('isAdmin', 'true');
localStorage.setItem('user_id', '123');
```

### ❌ NEVER

```python
# ❌ BAD: Don't read auth from request parameters
@app.route('/admin')
def admin():
    is_admin = request.args.get('is_admin')  # ❌ Hackable!
    if is_admin:
        return admin_data
```

### ❌ NEVER

```python
# ❌ BAD: Don't skip server validation
@app.route('/api/admin')
def admin():
    # Missing decorator! Anyone can access!
    return render_template('admin.html')
```

---

## ✅ Best Practices Implemented

1. **Passwords hashed with bcrypt** via `werkzeug.security`
   - Cannot access original password from database
   
2. **Sessions are server-side**
   - Client cannot tamper with session data
   - Cryptographically signed
   
3. **HTTP-only cookies**
   - JavaScript cannot read session cookies
   - Prevents XSS token theft
   
4. **CSRF protection**
   - `SameSite=Lax` cookie policy
   - Prevents cross-site form submission attacks
   
5. **Admin checks in database**
   - Server fetches and validates `user.is_admin` flag
   - Not trusting client-provided values

---

## 🚨 Production Deployment Checklist

Before deploying to production:

- [ ] Generate a new `SECRET_KEY` (see command above)
- [ ] Set `FLASK_ENV=production` 
- [ ] Use HTTPS only (`SESSION_COOKIE_SECURE=True`)
- [ ] Use a production database (PostgreSQL, not SQLite)
- [ ] Set strong CORS origins (not `*`)
- [ ] Enable HTTPS/TLS on your server
- [ ] Use environment secrets manager (AWS Secrets, Vault, etc.)
- [ ] Add rate limiting on `/api/login`
- [ ] Add request logging and monitoring
- [ ] Enable database backups
- [ ] Set up intrusion detection

---

## 📚 References

- [OWASP: Session Management](https://owasp.org/www-community/attacks/Session_fixation)
- [Flask Security Best Practices](https://flask.palletsprojects.com/en/3.0.x/security/)
- [Werkzeug Password Hashing](https://werkzeug.palletsprojects.com/en/3.0.x/security/)
- [HTTP-only Cookies](https://owasp.org/www-community/attacks/xss/#stored-xss-attacks)

---

## 🐛 Reporting Security Issues

If you discover a security vulnerability, please **DO NOT** open a public issue.

Instead, email: [security@yourproject.com]

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if you have one)
