# ABLUSO Frontend-Backend Endpoint Mapping & Logic Flow

## Authentication Flow
```
Login Process:
1. User enters credentials → `/login` page
2. Frontend calls → `/api/v1/auth/login` (POST)
3. Backend validates → Returns JWT token + user data
4. Frontend stores → localStorage: access_token, user
5. Redirect → `/dashboard` (protected route)

Token Validation:
- Every protected route checks token via AuthContext
- Invalid token → Redirect to `/login`
- Valid token → Allow access

Logout Process:
1. User clicks logout → Navbar
2. Frontend calls → `/api/v1/auth/logout` (POST)  
3. Clear localStorage → Remove token & user data
4. Redirect → `/login`
```

## Current Frontend Pages & Backend Integration Status

### ✅ Implemented & Connected
| Frontend Page | Backend Endpoints | Status |
|---------------|-------------------|---------|
| `/login` | `/api/v1/auth/login` | ✅ Connected |
| `/dashboard` | Multiple dashboard endpoints | ⚠️ Mock data only |

### 🚧 Partially Implemented
| Frontend Page | Missing Backend Integration |
|---------------|----------------------------|
| `/dashboard` | • `/api/v1/dashboard/overview`<br>• `/api/v1/threats/` (recent)<br>• `/api/v1/monitoring/health` |
| `/threats` | • All threat detection endpoints |
| `/incidents` | • No backend endpoints defined |
| `/analytics` | • `/api/v1/dashboard/threat-timeline`<br>• `/api/v1/dashboard/threat-distribution` |

### ❌ Missing Frontend Pages
| Backend Endpoints Available | Missing Frontend |
|-----------------------------|------------------|
| `/api/v1/admin/*` (all) | Admin panel |
| `/api/v1/files/*` (all) | File management interface |
| `/api/v1/notifications/*` | Full notifications center |
| `/api/v1/monitoring/*` | System monitoring dashboard |

## Recommended Implementation Priority

### High Priority (Essential Functionality)
1. **Connect Dashboard to Real Data**
   - Integrate dashboard stats with `/api/v1/dashboard/overview`
   - Replace mock threat data with `/api/v1/threats/`
   - Add real-time system status from `/api/v1/monitoring/health`

2. **Threat Detection Page**
   - Create `/app/threats/page.tsx`
   - List threats with filtering/pagination
   - Threat detail views
   - Manual threat creation interface

3. **System Monitoring Integration**
   - Real-time monitoring status
   - System health indicators  
   - Detection engine management

### Medium Priority (Enhanced Experience)
4. **File Management Interface**
   - Create `/app/files/page.tsx`
   - File upload for threat samples/configs
   - File listing and management
   - Download/quarantine capabilities

5. **Notifications System**
   - Enhance NotificationPanel component
   - Real-time WebSocket notifications
   - Mark as read/unread functionality

### Low Priority (Admin Features)
6. **Admin Panel**
   - Create `/app/admin/page.tsx` (AdminRoute protected)
   - User management interface
   - System configuration
   - Audit logs display

## Logic Flow Improvements Needed

### 1. Authentication Flow Enhancement
```typescript
// Current Issue: Basic token check
// Improvement: Add token refresh, role-based access

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  permissions: string[]
}

// Add role-based route protection
<AdminRoute> // Only admin users
<AnalystRoute> // Admin + Analyst users  
<ProtectedRoute> // Any authenticated user
```

### 2. Real-time Data Updates
```typescript
// Current Issue: Static/mock data
// Improvement: WebSocket integration

// WebSocket events to implement:
- 'new_threat': Update threat counters
- 'system_alert': Show system notifications  
- 'detection_engine_status': Update engine status
- 'user_notification': Personal notifications
```

### 3. Error Handling & Loading States
```typescript
// Current Issue: Basic error handling
// Improvement: Comprehensive error boundaries

interface ApiState<T> {
  data: T | null
  loading: boolean
  error: ApiError | null
}

// Global error handling for:
- Network failures
- Authentication errors  
- Permission denied
- Server errors
```

### 4. State Management
```typescript
// Current Issue: Local state only
// Consideration: Global state management

// Recommended patterns:
- React Context for auth state (✅ implemented)
- React Query for API data caching
- Zustand for complex state management
```

## Missing Backend Integrations

### Dashboard Page (`/dashboard`)
**Current**: Mock data arrays
**Required Backend Calls**:
```typescript
// Replace mock data with:
const dashboardData = await apiClient.getDashboardOverview()
const recentThreats = await apiClient.getThreats({ limit: 10, sort: 'recent' })
const systemHealth = await apiClient.getSystemHealth()
const detectionEngines = await apiClient.getDetectionEngines()
```

### WebSocket Integration
**Missing**: Real-time updates
**Implementation Needed**:
```typescript
// In useEffect:
const wsClient = createWebSocketClient(token)
await wsClient.connect()

wsClient.subscribe('new_threat', handleNewThreat)
wsClient.subscribe('system_alert', handleSystemAlert)
wsClient.subscribe('notification', handleNotification)
```

## Security Improvements Needed

### 1. Token Management
- Implement token refresh mechanism
- Add token expiry handling
- Secure token storage (consider httpOnly cookies)

### 2. Route Protection
- Add loading states for protected routes
- Implement role-based access control
- Add unauthorized access logging

### 3. API Security  
- Add request/response interceptors
- Implement CSRF protection
- Add API rate limiting handling

## Performance Optimizations Completed ✅

### 1. Animation Optimizations
- Reduced animation durations (300ms → 200ms)
- Removed unnecessary motion components
- Simplified hover effects
- Kept essential animations for UX

### 2. Layout Optimizations  
- Changed from max-width containers to full viewport
- Improved responsive grid layouts
- Better use of screen real estate

### 3. Code Splitting Opportunities
- Lazy load admin components
- Defer non-critical animations
- Implement React.memo for heavy components

## Next Steps

1. **Immediate** (This Session):
   - ✅ Reduced animations for better performance
   - ✅ Added authentication protection
   - ✅ Refined layout to use full viewport
   - ✅ Documented comprehensive endpoint mapping

2. **Short Term** (Next Implementation):
   - Connect dashboard to real backend data
   - Implement WebSocket for real-time updates
   - Create threat detection page with backend integration

3. **Long Term** (Future Enhancements):
   - Build admin panel interface
   - Add file management system
   - Implement comprehensive monitoring dashboard