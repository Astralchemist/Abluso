import asyncio
import logging
from typing import Dict, Any, Optional, List
from contextlib import asynccontextmanager
import asyncpg
from datetime import datetime

from app.core.config import settings
from app.core.supabase.client import supabase_client

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Database connection and query management"""
    
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self._supabase = supabase_client
    
    async def init_pool(self, min_size: int = 10, max_size: int = 20):
        """Initialize database connection pool"""
        try:
            # Extract connection details from Supabase URL
            # Note: In production, you'd get these from Supabase connection pooling
            self.pool = await asyncpg.create_pool(
                host="localhost",  # Replace with actual Supabase host
                port=5432,
                user="postgres",
                password="password",
                database="postgres",
                min_size=min_size,
                max_size=max_size,
                command_timeout=60
            )
            logger.info("Database pool initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize database pool: {e}")
            raise
    
    async def close_pool(self):
        """Close database connection pool"""
        if self.pool:
            await self.pool.close()
            logger.info("Database pool closed")
    
    @asynccontextmanager
    async def get_connection(self):
        """Get database connection from pool"""
        if not self.pool:
            raise RuntimeError("Database pool not initialized")
        
        async with self.pool.acquire() as connection:
            yield connection
    
    async def execute_query(
        self, 
        query: str, 
        *args, 
        fetch_one: bool = False, 
        fetch_all: bool = False
    ) -> Any:
        """Execute a database query"""
        async with self.get_connection() as conn:
            try:
                if fetch_one:
                    result = await conn.fetchrow(query, *args)
                    return dict(result) if result else None
                elif fetch_all:
                    results = await conn.fetch(query, *args)
                    return [dict(row) for row in results]
                else:
                    return await conn.execute(query, *args)
            except Exception as e:
                logger.error(f"Database query failed: {e}")
                raise
    
    async def bulk_insert(
        self, 
        table: str, 
        data: List[Dict[str, Any]], 
        conflict_action: str = "DO NOTHING"
    ) -> int:
        """Perform bulk insert operation"""
        if not data:
            return 0
        
        columns = list(data[0].keys())
        placeholders = ", ".join([f"${i+1}" for i in range(len(columns))])
        column_names = ", ".join(columns)
        
        query = f"""
        INSERT INTO {table} ({column_names})
        VALUES ({placeholders})
        ON CONFLICT {conflict_action}
        """
        
        async with self.get_connection() as conn:
            try:
                async with conn.transaction():
                    inserted_count = 0
                    for row in data:
                        values = [row[col] for col in columns]
                        await conn.execute(query, *values)
                        inserted_count += 1
                    
                    logger.info(f"Bulk inserted {inserted_count} records into {table}")
                    return inserted_count
            except Exception as e:
                logger.error(f"Bulk insert failed: {e}")
                raise


class QueryBuilder:
    """SQL query builder utility"""
    
    def __init__(self, table: str):
        self.table = table
        self.query_parts = {
            "select": ["*"],
            "where": [],
            "joins": [],
            "order": [],
            "group": [],
            "having": [],
            "limit": None,
            "offset": None
        }
    
    def select(self, *columns: str) -> "QueryBuilder":
        """Add SELECT columns"""
        self.query_parts["select"] = list(columns)
        return self
    
    def where(self, condition: str, *args) -> "QueryBuilder":
        """Add WHERE condition"""
        self.query_parts["where"].append((condition, args))
        return self
    
    def join(self, table: str, condition: str) -> "QueryBuilder":
        """Add JOIN clause"""
        self.query_parts["joins"].append(f"JOIN {table} ON {condition}")
        return self
    
    def left_join(self, table: str, condition: str) -> "QueryBuilder":
        """Add LEFT JOIN clause"""
        self.query_parts["joins"].append(f"LEFT JOIN {table} ON {condition}")
        return self
    
    def order_by(self, column: str, direction: str = "ASC") -> "QueryBuilder":
        """Add ORDER BY clause"""
        self.query_parts["order"].append(f"{column} {direction}")
        return self
    
    def group_by(self, *columns: str) -> "QueryBuilder":
        """Add GROUP BY clause"""
        self.query_parts["group"].extend(columns)
        return self
    
    def having(self, condition: str) -> "QueryBuilder":
        """Add HAVING clause"""
        self.query_parts["having"].append(condition)
        return self
    
    def limit(self, count: int) -> "QueryBuilder":
        """Add LIMIT clause"""
        self.query_parts["limit"] = count
        return self
    
    def offset(self, count: int) -> "QueryBuilder":
        """Add OFFSET clause"""
        self.query_parts["offset"] = count
        return self
    
    def build(self) -> tuple[str, list]:
        """Build the final query"""
        query_parts = []
        args = []
        
        # SELECT
        columns = ", ".join(self.query_parts["select"])
        query_parts.append(f"SELECT {columns}")
        
        # FROM
        query_parts.append(f"FROM {self.table}")
        
        # JOINS
        if self.query_parts["joins"]:
            query_parts.extend(self.query_parts["joins"])
        
        # WHERE
        if self.query_parts["where"]:
            where_conditions = []
            for condition, condition_args in self.query_parts["where"]:
                # Replace ? with $n for PostgreSQL
                param_count = len(args) + 1
                formatted_condition = condition
                for _ in condition_args:
                    formatted_condition = formatted_condition.replace("?", f"${param_count}", 1)
                    param_count += 1
                
                where_conditions.append(formatted_condition)
                args.extend(condition_args)
            
            query_parts.append(f"WHERE {' AND '.join(where_conditions)}")
        
        # GROUP BY
        if self.query_parts["group"]:
            group_cols = ", ".join(self.query_parts["group"])
            query_parts.append(f"GROUP BY {group_cols}")
        
        # HAVING
        if self.query_parts["having"]:
            having_conditions = " AND ".join(self.query_parts["having"])
            query_parts.append(f"HAVING {having_conditions}")
        
        # ORDER BY
        if self.query_parts["order"]:
            order_cols = ", ".join(self.query_parts["order"])
            query_parts.append(f"ORDER BY {order_cols}")
        
        # LIMIT
        if self.query_parts["limit"]:
            query_parts.append(f"LIMIT {self.query_parts['limit']}")
        
        # OFFSET
        if self.query_parts["offset"]:
            query_parts.append(f"OFFSET {self.query_parts['offset']}")
        
        return " ".join(query_parts), args


class DatabaseMetrics:
    """Database performance metrics collector"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager
        self.query_stats = {}
        self.connection_stats = {
            "total_queries": 0,
            "failed_queries": 0,
            "avg_query_time": 0.0
        }
    
    async def get_connection_info(self) -> Dict[str, Any]:
        """Get database connection information"""
        if not self.db_manager.pool:
            return {"status": "disconnected"}
        
        return {
            "status": "connected",
            "pool_size": self.db_manager.pool.get_size(),
            "pool_min_size": self.db_manager.pool.get_min_size(),
            "pool_max_size": self.db_manager.pool.get_max_size(),
            "idle_connections": self.db_manager.pool.get_idle_size(),
            "total_queries": self.connection_stats["total_queries"],
            "failed_queries": self.connection_stats["failed_queries"],
            "avg_query_time": self.connection_stats["avg_query_time"]
        }
    
    async def get_table_stats(self, table_name: str) -> Dict[str, Any]:
        """Get statistics for a specific table"""
        try:
            query = """
            SELECT 
                schemaname,
                tablename,
                attname,
                n_distinct,
                most_common_vals,
                most_common_freqs,
                histogram_bounds
            FROM pg_stats 
            WHERE tablename = $1
            """
            
            stats = await self.db_manager.execute_query(
                query, table_name, fetch_all=True
            )
            
            return {
                "table_name": table_name,
                "statistics": stats,
                "last_updated": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to get table stats for {table_name}: {e}")
            return {"table_name": table_name, "error": str(e)}


# Global database manager instance
db_manager = DatabaseManager()
query_builder = QueryBuilder
db_metrics = DatabaseMetrics(db_manager)