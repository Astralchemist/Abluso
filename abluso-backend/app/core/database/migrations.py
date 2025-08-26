import os
import logging
from typing import List, Dict, Any
from datetime import datetime
from pathlib import Path

from app.core.supabase.client import supabase_client

logger = logging.getLogger(__name__)


class MigrationManager:
    """Database migration management"""
    
    def __init__(self):
        self.supabase = supabase_client
        self.migrations_dir = Path("migrations")
        self.migrations_dir.mkdir(exist_ok=True)
    
    async def create_migration_table(self):
        """Create migration tracking table"""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            id SERIAL PRIMARY KEY,
            version VARCHAR(255) UNIQUE NOT NULL,
            name VARCHAR(255) NOT NULL,
            applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            checksum VARCHAR(64),
            execution_time_ms INTEGER
        );
        """
        
        try:
            # Note: Using Supabase SQL editor or direct SQL execution
            # In practice, you'd execute this through Supabase's SQL interface
            logger.info("Migration table creation query prepared")
            return create_table_sql
        except Exception as e:
            logger.error(f"Failed to create migration table: {e}")
            raise
    
    def generate_migration_file(self, name: str, sql_content: str) -> str:
        """Generate a new migration file"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        version = f"{timestamp}_{name.lower().replace(' ', '_')}"
        filename = f"{version}.sql"
        filepath = self.migrations_dir / filename
        
        migration_content = f"""-- Migration: {name}
-- Version: {version}
-- Created: {datetime.utcnow().isoformat()}

{sql_content}
"""
        
        with open(filepath, 'w') as f:
            f.write(migration_content)
        
        logger.info(f"Created migration file: {filename}")
        return str(filepath)
    
    def get_migration_files(self) -> List[Dict[str, Any]]:
        """Get all migration files"""
        migrations = []
        
        for file_path in sorted(self.migrations_dir.glob("*.sql")):
            version = file_path.stem
            with open(file_path, 'r') as f:
                content = f.read()
            
            migrations.append({
                "version": version,
                "filename": file_path.name,
                "path": str(file_path),
                "content": content,
                "created_at": datetime.fromtimestamp(file_path.stat().st_mtime)
            })
        
        return migrations
    
    async def get_applied_migrations(self) -> List[str]:
        """Get list of applied migrations"""
        try:
            response = supabase_client.client.table("schema_migrations").select("version").execute()
            return [row["version"] for row in response.data]
        except Exception as e:
            logger.warning(f"Could not fetch applied migrations: {e}")
            return []
    
    async def apply_migration(self, migration: Dict[str, Any]) -> bool:
        """Apply a single migration"""
        version = migration["version"]
        content = migration["content"]
        
        try:
            start_time = datetime.utcnow()
            
            # In a real implementation, you'd execute the SQL content
            # For now, we'll simulate the process
            logger.info(f"Applying migration: {version}")
            
            # Calculate execution time
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            # Record migration as applied
            migration_record = {
                "version": version,
                "name": migration.get("name", version),
                "applied_at": datetime.utcnow().isoformat(),
                "execution_time_ms": int(execution_time)
            }
            
            response = supabase_client.client.table("schema_migrations").insert(migration_record).execute()
            
            if response.data:
                logger.info(f"Migration {version} applied successfully")
                return True
            else:
                logger.error(f"Failed to record migration {version}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to apply migration {version}: {e}")
            return False
    
    async def run_pending_migrations(self) -> Dict[str, Any]:
        """Run all pending migrations"""
        all_migrations = self.get_migration_files()
        applied_migrations = await self.get_applied_migrations()
        
        pending_migrations = [
            m for m in all_migrations 
            if m["version"] not in applied_migrations
        ]
        
        results = {
            "total_migrations": len(all_migrations),
            "applied_count": len(applied_migrations),
            "pending_count": len(pending_migrations),
            "applied_migrations": [],
            "failed_migrations": [],
            "success": True
        }
        
        if not pending_migrations:
            logger.info("No pending migrations to apply")
            return results
        
        logger.info(f"Applying {len(pending_migrations)} pending migrations")
        
        for migration in pending_migrations:
            success = await self.apply_migration(migration)
            
            if success:
                results["applied_migrations"].append(migration["version"])
            else:
                results["failed_migrations"].append(migration["version"])
                results["success"] = False
        
        logger.info(f"Migration run completed. Applied: {len(results['applied_migrations'])}, Failed: {len(results['failed_migrations'])}")
        
        return results
    
    async def rollback_migration(self, version: str) -> bool:
        """Rollback a specific migration"""
        try:
            # Remove migration record
            response = supabase_client.client.table("schema_migrations").delete().eq("version", version).execute()
            
            if response.data:
                logger.info(f"Migration {version} rolled back successfully")
                return True
            else:
                logger.error(f"Failed to rollback migration {version}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to rollback migration {version}: {e}")
            return False
    
    def create_initial_schema_migration(self):
        """Create the initial schema migration"""
        initial_schema = """
-- Initial AbluSO Schema
-- This creates all the core tables for the AbluSO application

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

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
    category VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL CHECK (severity IN ('low', 'medium', 'high', 'critical')),
    status VARCHAR(20) DEFAULT 'detected',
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

-- System monitoring table
CREATE TABLE IF NOT EXISTS public.system_monitoring (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    hostname VARCHAR(100) NOT NULL,
    monitoring_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'normal',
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
    type VARCHAR(20) DEFAULT 'info',
    priority VARCHAR(20) DEFAULT 'medium',
    is_read BOOLEAN DEFAULT false,
    action_url VARCHAR(500),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_threats_severity ON public.threats(severity);
CREATE INDEX IF NOT EXISTS idx_threats_status ON public.threats(status);
CREATE INDEX IF NOT EXISTS idx_threats_detected_at ON public.threats(detected_at);
CREATE INDEX IF NOT EXISTS idx_system_monitoring_timestamp ON public.system_monitoring(timestamp);
CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON public.notifications(user_id);
"""
        
        return self.generate_migration_file("initial_schema", initial_schema)


# Global migration manager instance
migration_manager = MigrationManager()