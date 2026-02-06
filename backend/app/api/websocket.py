from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.websocket_manager import WebSocketManager

router = APIRouter()
ws_manager = WebSocketManager()


@router.websocket("/ws/execute")
async def websocket_execute(websocket: WebSocket):
    """WebSocket for real-time execution updates"""
    await websocket.accept()
    client_id = str(id(websocket))
    
    try:
        while True:
            # Keep connection alive and handle incoming messages
            data = await websocket.receive_text()
            try:
                message = __import__('json').loads(data)
                # Handle client messages if needed
                await ws_manager.send_message(client_id, {
                    "type": "ack",
                    "message": "Connected"
                })
            except Exception:
                pass
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


@router.get("/ws/status")
async def ws_status():
    """Get WebSocket connection status"""
    return {
        "connected_clients": len(ws_manager.active_connections)
    }
