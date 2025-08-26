# ABLUSO Database Setup Guide

This guide helps you set up the database for the ABLUSO cybersecurity platform.

## Issue Resolution: JWT Secret Permission Error

**Problem**: `ERROR: 42501: permission denied to set parameter "app.jwt_secret"`

**Solution**: The JWT secret should be configured in your application environment variables, not at the database level.

## Setup Steps

### 1. Environment Configuration

1. Copy the environment file:
```bash
cd abluso-backend
cp .env.example .env
```

2. Update the `.env` file with your actual values:
```env
# Your Supabase project details
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_ANON_KEY=your-anon-key-here
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key-here

# Generate a new secret key
SECRET_KEY=your-super-secret-jwt-key-here
```

3. Generate a secure JWT secret key:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

### 2. Database Schema Setup

The corrected schema file (`supabase_schema.sql`) no longer attempts to set the JWT secret at the database level.

#### Option A: Using Supabase Dashboard
1. Go to your Supabase project dashboard
2. Navigate to SQL Editor
3. Copy and paste the contents of `supabase_schema.sql`
4. Execute the SQL

#### Option B: Using psql command line
```bash
psql "postgresql://postgres:[password]@db.[ref].supabase.co:5432/postgres" -f supabase_schema.sql
```

### 3. Verify Setup

After running the schema, you should have these tables:
- `public.users` - User management
- `public.threats` - Threat detection data
- `public.threat_indicators` - Threat indicators and IOCs
- `public.threat_timeline` - Threat activity logs
- `public.system_monitoring` - System metrics
- `public.notifications` - User notifications
- `public.user_sessions` - WebSocket session management
- `public.detection_engines` - Detection engine configurations
- `public.file_metadata` - File upload metadata
- `public.file_activity` - File activity logs
- `public.audit_logs` - Admin action audits
- `public.system_config` - System configuration

### 4. Default Detection Engines

The schema automatically creates these detection engines:
- **Exploit Chain Detector** - Chained exploitation detection
- **ROP Chain Detector** - Return-oriented programming attacks
- **Payload Analyzer** - Suspicious payload analysis
- **Persistence Hunter** - Persistence mechanism detection
- **Kernel Monitor** - Kernel-level activity monitoring
- **GPU Security Monitor** - GPU-related security events
- **Process Monitor** - Process activity tracking
- **Sandbox Escape Monitor** - Sandbox escape detection

### 5. Row Level Security (RLS)

The schema enables RLS with these policies:
- **Users**: Can only access their own data
- **Threats**: Analysts/admins see all, viewers see assigned
- **Files**: Users see their own files, admins see all
- **System Monitoring**: Only analysts and admins
- **Notifications**: Users see only their own
- **Audit Logs**: Admin-only access

### 6. Real-time Subscriptions

Real-time updates are enabled for:
- `public.threats` - Live threat detection
- `public.notifications` - Real-time alerts
- `public.system_monitoring` - System status updates

## Troubleshooting

### Permission Errors
If you encounter permission errors, ensure:
1. You're using the service role key (not anon key) for admin operations
2. Your Supabase user has the necessary permissions
3. RLS policies allow your user role to access the data

### Connection Issues
Check that:
1. Supabase URL and keys are correct in `.env`
2. Your IP is allowed in Supabase settings
3. Database is accessible (not paused)

### Missing Tables
If tables aren't created:
1. Check for SQL syntax errors in the console
2. Ensure you have CREATE privileges
3. Verify the schema executed completely

## Database Performance

The schema includes optimized indexes for:
- Threat queries by severity, status, category
- Time-based queries (detected_at, timestamp fields)
- User-based queries (assigned_to, user_id fields)
- File operations (hash lookups, type filtering)

## Security Considerations

1. **Environment Variables**: Never commit actual secrets to version control
2. **Service Role Key**: Treat as a database admin password
3. **JWT Secret**: Use a cryptographically secure random key
4. **Database Access**: Restrict IP access in Supabase settings
5. **Audit Logging**: All admin actions are logged

## Backend Integration

The backend expects these environment variables:
```env
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_key
SECRET_KEY=your_jwt_secret
```

The FastAPI application will handle JWT token creation and validation using the SECRET_KEY from environment variables, not from database settings.

## Testing the Setup

1. Start the backend:
```bash
cd abluso-backend
uvicorn app.main:app --reload
```

2. Check the health endpoint:
```bash
curl http://localhost:8000/health
```

3. Start the frontend:
```bash
cd frontend
npm run dev
```

4. Access the platform at `http://localhost:3000`

## Need Help?

If you encounter issues:
1. Check the application logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure database schema was applied successfully
4. Test database connectivity separately

The corrected setup removes the problematic JWT secret database configuration and uses proper application-level configuration instead.