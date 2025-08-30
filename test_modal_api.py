import requests
import sys
import os

def test_modal_api(image_path: str, language: str = "en"):
    """Test the Modal API with a local image"""
    
    # Replace with your actual Modal app URL after deployment
    MODAL_URL = "https://your-username--crop-disease-ai-fastapi-app.modal.run"
    
    if not os.path.exists(image_path):
        print(f"Error: Image file '{image_path}' not found")
        return
    
    print(f"🔍 Testing image: {image_path}")
    print(f"🌍 Language: {language}")
    print(f"🚀 Modal URL: {MODAL_URL}")
    
    try:
        with open(image_path, "rb") as f:
            files = {"file": f}
            data = {"language": language}
            
            print("📤 Sending request...")
            response = requests.post(f"{MODAL_URL}/predict", files=files, data=data, timeout=60)
            
            if response.status_code == 200:
                result = response.json()
                print("\n✅ SUCCESS!")
                print(f"🦠 Disease: {result['disease']}")
                print(f"📊 Confidence: {result['confidence']}")
                print(f"💊 Treatment: {result['treatment']}")
                print(f"💡 Advice: {result['advice']}")
                
                if 'description' in result:
                    print(f"📝 Description: {result['description']}")
                if 'prevention' in result:
                    print(f"🛡️ Prevention: {result['prevention']}")
                    
            else:
                print(f"\n❌ ERROR: {response.status_code}")
                print(f"Response: {response.text}")
                
    except Exception as e:
        print(f"\n❌ Exception: {str(e)}")

def test_health_check():
    """Test the health endpoint"""
    MODAL_URL = "https://your-username--crop-disease-ai-fastapi-app.modal.run"
    
    try:
        print("🏥 Testing health endpoint...")
        response = requests.get(f"{MODAL_URL}/health", timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Health check passed!")
            print(f"Status: {result['status']}")
            print(f"Message: {result['message']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Health check exception: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python test_modal_api.py <image_path> [language]")
        print("  python test_modal_api.py health")
        print("\nExamples:")
        print("  python test_modal_api.py leaf.jpg en")
        print("  python test_modal_api.py leaf.jpg sw")
        print("  python test_modal_api.py health")
        sys.exit(1)
    
    if sys.argv[1] == "health":
        test_health_check()
    else:
        image_path = sys.argv[1]
        language = sys.argv[2] if len(sys.argv) > 2 else "en"
        test_modal_api(image_path, language)
