"""Example: Trigger a CI failure event."""

import httpx
import asyncio


async def trigger_ci_failure_event():
    """Send a CI failure event to OpsOrchestrion."""
    
    event_data = {
        "event_type": "ci_failure",
        "source": "jenkins",
        "repo": "backend-service",
        "environment": "staging",
        "logs": """
        ERROR: Could not find a version that satisfies the requirement requests
        ModuleNotFoundError: No module named 'requests'
        Build failed with exit code 1
        """,
        "error_message": "Build failed due to missing Python dependency",
        "metadata": {
            "build_id": "12345",
            "branch": "main",
            "commit": "abc123",
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://localhost:8000/api/v1/events",
            json=event_data,
            timeout=30.0,
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")


if __name__ == "__main__":
    asyncio.run(trigger_ci_failure_event())
