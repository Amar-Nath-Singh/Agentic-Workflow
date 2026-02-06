from typing import Dict, Any
from fastapi import WebSocket
import json


class WebSocketManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str = None):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        connection_id = client_id or str(id(websocket))
        self.active_connections[connection_id] = websocket
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        for connection_id, connection in list(self.active_connections.items()):
            if connection == websocket:
                del self.active_connections[connection_id]
                break
    
    async def send_message(self, client_id: str, message: Dict[str, Any]):
        """Send a message to a specific client"""
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_json(message)
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast a message to all connected clients"""
        for websocket in self.active_connections.values():
            await websocket.send_json(message)
    
    async def send_update(self, execution_id: str, message: Dict[str, Any]):
        """Send execution update with execution_id for routing"""
        await self.broadcast({
            **message,
            "execution_id": execution_id
        })
