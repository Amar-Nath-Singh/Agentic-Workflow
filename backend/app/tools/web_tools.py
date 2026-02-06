import httpx
from typing import Any, Dict, Optional


async def web_search(query: str, shared_object: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Search the web using DuckDuckGo Instant Answer API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://ddg-api.vercel.app/search",
                params={"q": query, "num": 5}
            )
            data = response.json()
            
            results = []
            for item in data[:5]:
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("snippet", "")
                })
            
            return {
                "query": query,
                "results": results,
                "count": len(results)
            }
    except Exception as e:
        return {"error": str(e), "query": query}


async def http_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict] = None,
    body: Any = None,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Make HTTP requests"""
    try:
        async with httpx.AsyncClient() as client:
            request_params = {
                "url": url,
                "method": method,
                "headers": headers or {},
                "timeout": 30.0
            }
            
            if body is not None:
                if isinstance(body, dict):
                    request_params["json"] = body
                else:
                    request_params["content"] = str(body)
            
            response = await client.request(**request_params)
            
            return {
                "status_code": response.status_code,
                "url": url,
                "method": method,
                "headers": dict(response.headers),
                "text": response.text[:10000] if response.text else "",
                "success": 200 <= response.status_code < 300
            }
    except Exception as e:
        return {"error": str(e), "url": url, "method": method}
    """Search the web using DuckDuckGo Instant Answer API"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://ddg-api.vercel.app/search",
                params={"q": query, "num": 5}
            )
            data = response.json()
            
            results = []
            for item in data[:5]:
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("snippet", "")
                })
            
            return {
                "query": query,
                "results": results,
                "count": len(results)
            }
    except Exception as e:
        return {"error": str(e), "query": query}


async def http_request(
    url: str,
    method: str = "GET",
    headers: Optional[Dict] = None,
    body: Any = None,
    shared_object: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Make HTTP requests"""
    try:
        async with httpx.AsyncClient() as client:
            request_params = {
                "url": url,
                "method": method,
                "headers": headers or {},
                "timeout": 30.0
            }
            
            if body is not None:
                if isinstance(body, dict):
                    request_params["json"] = body
                else:
                    request_params["content"] = str(body)
            
            response = await client.request(**request_params)
            
            return {
                "status_code": response.status_code,
                "url": url,
                "method": method,
                "headers": dict(response.headers),
                "text": response.text[:10000] if response.text else "",
                "success": 200 <= response.status_code < 300
            }
    except Exception as e:
        return {"error": str(e), "url": url, "method": method}
