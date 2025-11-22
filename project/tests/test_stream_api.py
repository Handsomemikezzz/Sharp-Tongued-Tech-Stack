
from fastapi.testclient import TestClient
from backend.main import app
import json

client = TestClient(app)

def test_roast_stream():
    response = client.post("/api/roast", json={"target": "Java"})
    assert response.status_code == 200
    
    print("\n--- Stream Output ---")
    for line in response.iter_lines():
        if line:
            data = json.loads(line)
            print(f"[Type: {data.get('type')}] Content: {str(data)[:50]}...")
            
            if data['type'] == 'step':
                assert 'name' in data
                assert 'detail' in data
            elif data['type'] == 'result':
                assert 'content' in data

if __name__ == "__main__":
    try:
        test_roast_stream()
        print("\n✅ Test Passed!")
    except Exception as e:
        print(f"\n❌ Test Failed: {e}")

