from supabase import create_client, Client
from app.core.config import settings


class SupabaseClient:
    _instance = None
    _client: Client = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(SupabaseClient, cls).__new__(cls)
            cls._client = create_client(
                settings.SUPABASE_URL,
                settings.SUPABASE_ANON_KEY
            )
        return cls._instance

    @property
    def client(self) -> Client:
        return self._client

    @property
    def admin_client(self) -> Client:
        """Client with service role key for admin operations"""
        return create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_SERVICE_ROLE_KEY
        )


# Global instance
supabase_client = SupabaseClient()