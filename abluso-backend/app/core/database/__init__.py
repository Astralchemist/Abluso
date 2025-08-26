# Database utilities

from .connection import db_manager, supabase_client
from app.core.supabase.client import supabase_client as _supabase_client


def get_supabase():
    """
    Get Supabase client instance
    """
    return _supabase_client.client


def get_database_manager():
    """
    Get database manager instance
    """
    return db_manager


# Export commonly used functions
__all__ = [
    "get_supabase",
    "get_database_manager", 
    "db_manager",
    "supabase_client"
]