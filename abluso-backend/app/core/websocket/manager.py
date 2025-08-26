from fastapi import WebSocket
from typing import Dict, List
import json
import asyncio
from datetime import datetime


class WebSocketManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.client_subscriptions: Dict[str, List[str]] = {}

    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.client_subscriptions[client_id] = []
        await self.send_personal_message(
            json.dumps({
                "type": "connection_established",
                "client_id": client_id,
                "timestamp": datetime.utcnow().isoformat()
            }),
            client_id
        )

    def disconnect(self, websocket: WebSocket, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.client_subscriptions:
            del self.client_subscriptions[client_id]

    async def send_personal_message(self, message: str, client_id: str):
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            try:
                await websocket.send_text(message)
            except:
                # Connection is broken, remove it
                self.disconnect(websocket, client_id)

    async def broadcast(self, message: str):
        """Broadcast message to all connected clients"""
        disconnected_clients = []
        for client_id, websocket in self.active_connections.items():
            try:
                await websocket.send_text(message)
            except:
                disconnected_clients.append(client_id)
        
        # Clean up disconnected clients
        for client_id in disconnected_clients:
            if client_id in self.active_connections:
                del self.active_connections[client_id]
            if client_id in self.client_subscriptions:
                del self.client_subscriptions[client_id]

    async def subscribe_to_channel(self, client_id: str, channel: str):
        """Subscribe client to specific data channels"""
        if client_id in self.client_subscriptions:
            if channel not in self.client_subscriptions[client_id]:
                self.client_subscriptions[client_id].append(channel)

    async def unsubscribe_from_channel(self, client_id: str, channel: str):
        """Unsubscribe client from specific data channels"""
        if client_id in self.client_subscriptions:
            if channel in self.client_subscriptions[client_id]:
                self.client_subscriptions[client_id].remove(channel)

    async def send_to_channel(self, message: str, channel: str):
        """Send message to all clients subscribed to a specific channel"""
        for client_id, subscriptions in self.client_subscriptions.items():
            if channel in subscriptions:
                await self.send_personal_message(message, client_id)

    async def send_threat_alert(self, alert_data: dict):
        """Send real-time threat alert to all connected clients"""
        message = json.dumps({
            "type": "threat_alert",
            "data": alert_data,
            "timestamp": datetime.utcnow().isoformat()
        })
        await self.broadcast(message)

    async def send_system_status(self, status_data: dict, client_id: str = None):
        """Send system status update"""
        message = json.dumps({
            "type": "system_status",
            "data": status_data,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        if client_id:
            await self.send_personal_message(message, client_id)
        else:
            await self.broadcast(message)