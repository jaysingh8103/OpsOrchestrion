"""Example: Trigger an infrastructure drift event."""

import httpx
import asyncio


async def trigger_infra_drift_event():
    """Send an infrastructure drift event to OpsOrchestrion."""
    
    event_data = {
        "event_type": "infra_drift",
        "source": "terraform",
        "environment": "production",
        "metadata": {
            "workspace": "prod-us-east-1",
            "drifted_resources": [
                {
                    "type": "aws_security_group",
                    "name": "web-sg",
                    "drift": "ingress rule manually added"
                },
                {
                    "type": "aws_instance",
                    "name": "web-server-01",
                    "drift": "instance type changed from t3.medium to t3.large"
                }
            ],
            "severity": "medium"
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
    asyncio.run(trigger_infra_drift_event())
