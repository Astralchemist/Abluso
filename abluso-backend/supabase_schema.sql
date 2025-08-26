-- AbluSO Database Schema for Supabase

-- Enable Row Level Security
-- JWT secret is configured via environment variables in the application

-- Users table (extends Supabase auth.users)
CREATE TABLE IF NOT EXISTS public.users (
    id UUID REFERENCES auth.users(id) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    full_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'viewer' CHECK (role IN ('admin', 'analyst', 'viewer')),
    is_active BOOLEAN DEFAULT true,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'suspended')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Threats table
CREATE TABLE IF NOT EXISTS public.threats (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) NOT NULL CHECK (category IN (
        'exploit_chain', 'rop_chain', 'payload_analysis', 'persistence',
        'evasion', 'privilege_escalation', 'lateral_movement', 
        'data_exfiltration', 'system_compromise'
    )),
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status VARCHAR(20) DEFAULT 'detected' CHECK (status IN (
        'detected', 'investigating', 'confirmed', 'false_positive', 'resolved'
    )),
    source_ip INET,
    target_ip INET,
    source_file VARCHAR(500),
    detection_engine VARCHAR(100) NOT NULL,
    raw_data JSONB DEFAULT '{}',
    detected_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    assigned_to UUID REFERENCES public.users(id),
    resolved_at TIMESTAMP WITH TIME ZONE,
    notes TEXT
);

-- Threat indicators table
CREATE TABLE IF NOT EXISTS public.threat_indicators (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    threat_id UUID REFERENCES public.threats(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL, -- ip, domain, hash, file_path, etc.
    value VARCHAR(500) NOT NULL,
    confidence DECIMAL(3,2) DEFAULT 0.5 CHECK (confidence >= 0 AND confidence <= 1),
    first_seen TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_seen TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Threat timeline/activity log
CREATE TABLE IF NOT EXISTS public.threat_timeline (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    threat_id UUID REFERENCES public.threats(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.users(id),
    event_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- System monitoring data
CREATE TABLE IF NOT EXISTS public.system_monitoring (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    hostname VARCHAR(100) NOT NULL,
    monitoring_type VARCHAR(50) NOT NULL, -- kernel, gpu, process, ipc, sandbox
    status VARCHAR(20) DEFAULT 'normal' CHECK (status IN ('normal', 'warning', 'critical')),
    metrics JSONB NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    source_engine VARCHAR(100) NOT NULL
);

-- Notifications table
CREATE TABLE IF NOT EXISTS public.notifications (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id),
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    type VARCHAR(20) DEFAULT 'info' CHECK (type IN ('info', 'warning', 'error', 'success')),
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'critical')),
    is_read BOOLEAN DEFAULT false,
    action_url VARCHAR(500),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- User sessions for WebSocket management
CREATE TABLE IF NOT EXISTS public.user_sessions (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id) ON DELETE CASCADE,
    session_id VARCHAR(100) UNIQUE NOT NULL,
    ip_address INET,
    user_agent TEXT,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    last_activity TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Detection engine configurations
CREATE TABLE IF NOT EXISTS public.detection_engines (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    type VARCHAR(50) NOT NULL, -- threat_detection, system_monitoring, etc.
    description TEXT,
    config JSONB DEFAULT '{}',
    is_enabled BOOLEAN DEFAULT true,
    version VARCHAR(20),
    last_update TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_threats_severity ON public.threats(severity);
CREATE INDEX IF NOT EXISTS idx_threats_status ON public.threats(status);
CREATE INDEX IF NOT EXISTS idx_threats_category ON public.threats(category);
CREATE INDEX IF NOT EXISTS idx_threats_detected_at ON public.threats(detected_at);
CREATE INDEX IF NOT EXISTS idx_threats_assigned_to ON public.threats(assigned_to);

CREATE INDEX IF NOT EXISTS idx_threat_indicators_threat_id ON public.threat_indicators(threat_id);
CREATE INDEX IF NOT EXISTS idx_threat_indicators_type ON public.threat_indicators(type);
CREATE INDEX IF NOT EXISTS idx_threat_indicators_value ON public.threat_indicators(value);

CREATE INDEX IF NOT EXISTS idx_threat_timeline_threat_id ON public.threat_timeline(threat_id);
CREATE INDEX IF NOT EXISTS idx_threat_timeline_timestamp ON public.threat_timeline(timestamp);

CREATE INDEX IF NOT EXISTS idx_system_monitoring_hostname ON public.system_monitoring(hostname);
CREATE INDEX IF NOT EXISTS idx_system_monitoring_type ON public.system_monitoring(monitoring_type);
CREATE INDEX IF NOT EXISTS idx_system_monitoring_timestamp ON public.system_monitoring(timestamp);

CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON public.notifications(is_read);
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON public.notifications(created_at);

CREATE INDEX IF NOT EXISTS idx_user_sessions_user_id ON public.user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_session_id ON public.user_sessions(session_id);

-- Row Level Security Policies

-- Users can only see their own data
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own profile" ON public.users
    FOR SELECT USING (auth.uid() = id);
CREATE POLICY "Users can update own profile" ON public.users
    FOR UPDATE USING (auth.uid() = id);

-- Threats - analysts and admins can see all, viewers can see assigned
ALTER TABLE public.threats ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Admins and analysts can view all threats" ON public.threats
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid() AND role IN ('admin', 'analyst')
        )
    );
CREATE POLICY "Viewers can see assigned threats" ON public.threats
    FOR SELECT USING (
        assigned_to = auth.uid() OR
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid() AND role IN ('admin', 'analyst')
        )
    );

-- System monitoring - only admins and analysts
ALTER TABLE public.system_monitoring ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Admins and analysts can view monitoring" ON public.system_monitoring
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM public.users 
            WHERE id = auth.uid() AND role IN ('admin', 'analyst')
        )
    );

-- Notifications - users can only see their own
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Users can view own notifications" ON public.notifications
    FOR SELECT USING (user_id = auth.uid());
CREATE POLICY "Users can update own notifications" ON public.notifications
    FOR UPDATE USING (user_id = auth.uid());

-- Functions for automatic timestamp updates
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers for updated_at
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON public.users 
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

CREATE TRIGGER update_threats_updated_at 
    BEFORE UPDATE ON public.threats 
    FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

-- Real-time subscriptions setup
ALTER PUBLICATION supabase_realtime ADD TABLE public.threats;
ALTER PUBLICATION supabase_realtime ADD TABLE public.notifications;
ALTER PUBLICATION supabase_realtime ADD TABLE public.system_monitoring;

-- File metadata table
CREATE TABLE IF NOT EXISTS public.file_metadata (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size BIGINT NOT NULL,
    file_hash VARCHAR(64) NOT NULL,
    mime_type VARCHAR(100),
    file_type VARCHAR(50) NOT NULL CHECK (file_type IN ('threat_sample', 'config', 'report', 'backup')),
    config_type VARCHAR(50),
    description TEXT,
    tags TEXT[], -- Array of tags
    uploaded_by UUID REFERENCES public.users(id) NOT NULL,
    uploaded_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'uploaded' CHECK (status IN (
        'uploaded', 'scanning', 'clean', 'infected', 'suspicious', 'quarantined', 'deleted', 'failed'
    )),
    scan_result JSONB DEFAULT '{}',
    scanned_at TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE,
    deleted_by UUID REFERENCES public.users(id)
);

-- File activity log table
CREATE TABLE IF NOT EXISTS public.file_activity (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_id UUID REFERENCES public.file_metadata(id) ON DELETE CASCADE,
    user_id UUID REFERENCES public.users(id) NOT NULL,
    action VARCHAR(50) NOT NULL, -- upload, download, delete, share, scan, bulk_download
    details JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ip_address INET,
    user_agent TEXT
);

-- File sharing table
CREATE TABLE IF NOT EXISTS public.file_shares (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    file_id UUID REFERENCES public.file_metadata(id) ON DELETE CASCADE,
    shared_by UUID REFERENCES public.users(id) NOT NULL,
    shared_with UUID REFERENCES public.users(id) NOT NULL,
    permissions TEXT[] DEFAULT ARRAY['read'], -- read, download, delete
    expires_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    accessed_at TIMESTAMP WITH TIME ZONE
);

-- Audit logs table for admin actions
CREATE TABLE IF NOT EXISTS public.audit_logs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    user_id UUID REFERENCES public.users(id) NOT NULL,
    action VARCHAR(100) NOT NULL,
    details JSONB DEFAULT '{}',
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    ip_address INET,
    user_agent TEXT
);

-- System configuration table
CREATE TABLE IF NOT EXISTS public.system_config (
    key VARCHAR(100) PRIMARY KEY,
    value TEXT NOT NULL,
    description TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_by UUID REFERENCES public.users(id)
);

-- Enable RLS for new tables
ALTER TABLE public.file_metadata ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.file_activity ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.file_shares ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.system_config ENABLE ROW LEVEL SECURITY;

-- RLS Policies for file_metadata
CREATE POLICY "Users can view their own files" ON public.file_metadata
    FOR SELECT USING (uploaded_by = auth.uid() OR EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Users can insert their own files" ON public.file_metadata
    FOR INSERT WITH CHECK (uploaded_by = auth.uid());

CREATE POLICY "Users can update their own files" ON public.file_metadata
    FOR UPDATE USING (uploaded_by = auth.uid() OR EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

CREATE POLICY "Users can delete their own files or admins can delete any" ON public.file_metadata
    FOR DELETE USING (uploaded_by = auth.uid() OR EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

-- RLS Policies for file_activity
CREATE POLICY "Users can view file activity for their files" ON public.file_activity
    FOR SELECT USING (user_id = auth.uid() OR EXISTS (
        SELECT 1 FROM public.file_metadata WHERE id = file_activity.file_id AND uploaded_by = auth.uid()
    ) OR EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

-- RLS Policies for audit_logs
CREATE POLICY "Only admins can view audit logs" ON public.audit_logs
    FOR SELECT USING (EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

-- RLS Policies for system_config
CREATE POLICY "Only admins can manage system config" ON public.system_config
    FOR ALL USING (EXISTS (
        SELECT 1 FROM public.users WHERE id = auth.uid() AND role = 'admin'
    ));

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_file_metadata_uploaded_by ON public.file_metadata(uploaded_by);
CREATE INDEX IF NOT EXISTS idx_file_metadata_file_hash ON public.file_metadata(file_hash);
CREATE INDEX IF NOT EXISTS idx_file_metadata_file_type ON public.file_metadata(file_type);
CREATE INDEX IF NOT EXISTS idx_file_metadata_status ON public.file_metadata(status);
CREATE INDEX IF NOT EXISTS idx_file_activity_file_id ON public.file_activity(file_id);
CREATE INDEX IF NOT EXISTS idx_file_activity_user_id ON public.file_activity(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON public.audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON public.audit_logs(timestamp);

-- Insert default detection engines
INSERT INTO public.detection_engines (name, type, description, config) VALUES
('Exploit Chain Detector', 'threat_detection', 'Detects chained exploitation attempts', '{"enabled": true, "sensitivity": "medium"}'),
('ROP Chain Detector', 'threat_detection', 'Identifies return-oriented programming attacks', '{"enabled": true, "sensitivity": "high"}'),
('Payload Analyzer', 'threat_detection', 'Analyzes suspicious payloads', '{"enabled": true, "auto_quarantine": false}'),
('Persistence Hunter', 'threat_detection', 'Hunts for persistence mechanisms', '{"enabled": true, "deep_scan": true}'),
('Kernel Monitor', 'system_monitoring', 'Monitors kernel-level activities', '{"enabled": true, "log_level": "info"}'),
('GPU Security Monitor', 'system_monitoring', 'Monitors GPU-related security events', '{"enabled": true, "shader_analysis": true}'),
('Process Monitor', 'system_monitoring', 'Tracks process activities', '{"enabled": true, "track_children": true}'),
('Sandbox Escape Monitor', 'system_monitoring', 'Detects sandbox escape attempts', '{"enabled": true, "alert_threshold": "medium"}')
ON CONFLICT (name) DO NOTHING;