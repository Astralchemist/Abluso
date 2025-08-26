# ABLUSO Frontend

Advanced cybersecurity platform interface built for SOC analysts, penetration testers, and security professionals with sophisticated threat detection capabilities.

## Features

### Core Platform
- **Dark Cyber Theme**: Professional black/white layout with cyber-green accents optimized for 24/7 SOC operations
- **Real-time Dashboard**: Live threat monitoring with WebSocket connections for instant updates
- **Advanced Analytics**: Sophisticated threat intelligence with interactive charts and metrics
- **Incident Response**: Complete workflow management for security incidents
- **File Analysis**: Comprehensive file upload, scanning, and quarantine system
- **User Management**: Role-based access control with admin panel

### SOC-Focused Features
- **Threat Detection Center**: Real-time monitoring of multiple detection engines (JIT, Kernel, Persistence, GPU, LOTL)
- **Live Notifications**: Sliding notification panel with priority-based alerting
- **System Health Monitoring**: Resource utilization and detection engine performance tracking
- **Advanced Filtering**: Multi-parameter filtering across all data views
- **Export Capabilities**: CSV/JSON export for reporting and analysis
- **Responsive Design**: Optimized for SOC workstations and mobile incident response

### Detection Engines Integration
- **JIT Detection**: Browser exploit monitoring with V8 engine analysis
- **Kernel Monitor**: Use-after-free vulnerability detection
- **Persistence Hunter**: Multi-vector persistence mechanism detection
- **GPU Security**: Sandbox escape monitoring via GPU processes
- **LOTL Detection**: Living-off-the-land technique identification
- **Attack Chain Correlation**: Cross-technique threat correlation

## Tech Stack

- **Frontend**: Next.js 14 (App Router), React 18, TypeScript
- **Styling**: Tailwind CSS with custom cyber theme
- **Animation**: Framer Motion for smooth transitions
- **Charts**: Recharts for analytics visualization
- **Icons**: Lucide React for consistent iconography
- **Notifications**: React Hot Toast for user feedback
- **Real-time**: WebSocket client for live updates

## Quick Start

```bash
# Install dependencies
npm install

# Create environment file
cp .env.example .env.local

# Start development server
npm run dev

# Build for production
npm run build
npm start
```

## Pages & Features

### Dashboard (`/dashboard`)
- System overview with key metrics
- Recent threat activity feed
- System status monitoring
- Quick action buttons

### Threats (`/threats`) 
- Real-time threat detection feed
- Advanced filtering and search
- Threat severity classification
- Detailed threat analysis

### Files (`/files`)
- File upload with drag-and-drop
- Automated scanning and analysis
- Quarantine management
- File metadata and versioning

### Analytics (`/analytics`)
- Threat trend analysis
- Detection engine performance
- Attack vector distribution
- System resource utilization
- Incident response metrics

### Incidents (`/incidents`)
- Incident creation and management
- Response action workflows
- Timeline tracking
- Status progression

### Admin (`/admin`)
- User management
- Role-based permissions
- System configuration
- Audit logging

## Design Principles

- **SOC-Optimized**: Designed for security operations centers with high-density information displays
- **Actionable Data**: Every metric and alert leads to specific actions analysts can take
- **Minimal Cognitive Load**: Clean interfaces that reduce fatigue during long monitoring sessions
- **Terminal Aesthetics**: Familiar command-line inspired design for technical users
- **Rapid Triage**: Quick visual indicators for threat severity and system status

## Color Scheme & Theme

```css
/* Primary Colors */
--cyber-green: #00ff88    /* Primary actions, status indicators */
--cyber-orange: #ff7b00   /* Warnings, moderate threats */
--cyber-blue: #00d9ff     /* Information, system status */
--cyber-red: #ff0040      /* Critical alerts, high threats */
--cyber-purple: #a855f7   /* Advanced features */

/* Background Layers */
--dark-50: #18181b        /* Primary background */
--dark-100: #27272a       /* Card backgrounds */
--dark-200: #3f3f46       /* Input backgrounds */
--dark-300: #52525b       /* Borders, dividers */

/* Text Hierarchy */
--text-white: #ffffff     /* Primary text */
--text-dark-300: #d4d4d8  /* Secondary text */
--text-dark-400: #a1a1aa  /* Tertiary text */
--text-dark-500: #71717a  /* Disabled text */
```

## Backend Integration

The frontend connects to the FastAPI backend via:
- REST API endpoints for CRUD operations
- WebSocket connections for real-time updates
- File upload with progress tracking
- JWT authentication with role-based access

## Development

```bash
# Environment setup
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000

# Run with backend
npm run dev  # Frontend on :3000
# Backend should run on :8000
```

Open [http://localhost:3000](http://localhost:3000) to access the platform.

## Login Credentials (Development)

- **Admin**: admin@abluso.com / admin123
- **Analyst**: analyst@abluso.com / analyst123  
- **Viewer**: viewer@abluso.com / viewer123