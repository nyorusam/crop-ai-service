# 🧪 Usage Examples

This document provides comprehensive examples for integrating with the Crop Disease AI Service.

## Table of Contents

1. [Basic Examples](#basic-examples)
2. [Programming Language Examples](#programming-language-examples)
3. [Framework Integrations](#framework-integrations)
4. [Mobile App Examples](#mobile-app-examples)
5. [Batch Processing](#batch-processing)
6. [Error Handling Patterns](#error-handling-patterns)

---

## Basic Examples

### Simple cURL Test
```bash
# Test with English response
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-assets/images.jpg" \
  -F "language=en"

# Test with Swahili response
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-assets/images1.jpg" \
  -F "language=sw"
```

### Check Service Health
```bash
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"
```

---

## Programming Language Examples

### Python Examples

#### Basic Implementation
```python
import requests
import json
from pathlib import Path

def predict_plant_disease(image_path, language="en"):
    """
    Predict plant disease from image file
    
    Args:
        image_path (str): Path to the plant image
        language (str): Response language ('en' or 'sw')
    
    Returns:
        dict: Prediction results
    """
    url = "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict"
    
    with open(image_path, 'rb') as image_file:
        files = {'file': image_file}
        data = {'language': language}
        
        try:
            response = requests.post(url, files=files, data=data, timeout=300)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "status": "error"}

# Usage examples
if __name__ == "__main__":
    # Test with English
    result_en = predict_plant_disease("plant-image.jpg", "en")
    print("English result:", json.dumps(result_en, indent=2))
    
    # Test with Swahili
    result_sw = predict_plant_disease("plant-image.jpg", "sw")
    print("Swahili result:", json.dumps(result_sw, indent=2))
```

#### Advanced Python Class
```python
import requests
import json
import time
from typing import Dict, Optional, List
from pathlib import Path

class CropDiseaseClient:
    """Advanced client for Crop Disease AI Service"""
    
    def __init__(self, base_url: str = "https://snyoru--crop-disease-ai-fastapi-app.modal.run"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'CropDiseaseClient/1.0.0'
        })
    
    def health_check(self) -> Dict:
        """Check service health"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "status": "error"}
    
    def predict(self, image_path: str, language: str = "en") -> Dict:
        """Predict plant disease with detailed response"""
        if not Path(image_path).exists():
            return {"error": "Image file not found", "status": "error"}
        
        if language not in ["en", "sw"]:
            return {"error": "Language must be 'en' or 'sw'", "status": "error"}
        
        with open(image_path, 'rb') as image_file:
            files = {'file': image_file}
            data = {'language': language}
            
            try:
                response = self.session.post(
                    f"{self.base_url}/predict",
                    files=files,
                    data=data,
                    timeout=300
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                return {"error": str(e), "status": "error"}
    
    def batch_predict(self, image_paths: List[str], language: str = "en") -> List[Dict]:
        """Process multiple images"""
        results = []
        for image_path in image_paths:
            print(f"Processing {image_path}...")
            result = self.predict(image_path, language)
            result['image_path'] = image_path
            results.append(result)
            time.sleep(1)  # Rate limiting
        return results
    
    def get_service_info(self) -> Dict:
        """Get service information"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=30)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"error": str(e), "status": "error"}

# Usage
client = CropDiseaseClient()

# Check if service is healthy
health = client.health_check()
print("Service health:", health)

# Single prediction
result = client.predict("test-image.jpg", "sw")
print("Prediction:", result)

# Batch processing
images = ["image1.jpg", "image2.jpg", "image3.jpg"]
batch_results = client.batch_predict(images, "en")
print("Batch results:", batch_results)
```

### JavaScript Examples

#### Node.js Implementation
```javascript
const fs = require('fs');
const FormData = require('form-data');
const axios = require('axios');

class CropDiseaseAPI {
    constructor(baseUrl = "https://snyoru--crop-disease-ai-fastapi-app.modal.run") {
        this.baseUrl = baseUrl;
        this.client = axios.create({
            timeout: 300000, // 5 minutes
            headers: {
                'User-Agent': 'CropDiseaseAPI-Node/1.0.0'
            }
        });
    }
    
    async healthCheck() {
        try {
            const response = await this.client.get(`${this.baseUrl}/health`);
            return response.data;
        } catch (error) {
            return { error: error.message, status: 'error' };
        }
    }
    
    async predict(imagePath, language = 'en') {
        try {
            if (!fs.existsSync(imagePath)) {
                throw new Error('Image file not found');
            }
            
            const formData = new FormData();
            formData.append('file', fs.createReadStream(imagePath));
            formData.append('language', language);
            
            const response = await this.client.post(
                `${this.baseUrl}/predict`,
                formData,
                {
                    headers: formData.getHeaders()
                }
            );
            
            return response.data;
        } catch (error) {
            return { error: error.message, status: 'error' };
        }
    }
    
    async batchPredict(imagePaths, language = 'en') {
        const results = [];
        for (const imagePath of imagePaths) {
            console.log(`Processing ${imagePath}...`);
            const result = await this.predict(imagePath, language);
            result.imagePath = imagePath;
            results.push(result);
            
            // Rate limiting
            await new Promise(resolve => setTimeout(resolve, 1000));
        }
        return results;
    }
}

// Usage
async function main() {
    const api = new CropDiseaseAPI();
    
    // Health check
    const health = await api.healthCheck();
    console.log('Health:', health);
    
    // Single prediction
    const result = await api.predict('plant-image.jpg', 'en');
    console.log('Prediction:', result);
    
    // Batch processing
    const images = ['image1.jpg', 'image2.jpg'];
    const batchResults = await api.batchPredict(images, 'sw');
    console.log('Batch results:', batchResults);
}

main().catch(console.error);
```

#### Browser JavaScript
```javascript
class CropDiseaseWebAPI {
    constructor(baseUrl = "https://snyoru--crop-disease-ai-fastapi-app.modal.run") {
        this.baseUrl = baseUrl;
    }
    
    async healthCheck() {
        try {
            const response = await fetch(`${this.baseUrl}/health`);
            return await response.json();
        } catch (error) {
            return { error: error.message, status: 'error' };
        }
    }
    
    async predict(imageFile, language = 'en') {
        try {
            const formData = new FormData();
            formData.append('file', imageFile);
            formData.append('language', language);
            
            const response = await fetch(`${this.baseUrl}/predict`, {
                method: 'POST',
                body: formData
            });
            
            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'Prediction failed');
            }
            
            return result;
        } catch (error) {
            return { error: error.message, status: 'error' };
        }
    }
}

// Usage in HTML
/*
<input type="file" id="imageInput" accept="image/*">
<select id="languageSelect">
    <option value="en">English</option>
    <option value="sw">Swahili</option>
</select>
<button onclick="predictDisease()">Predict Disease</button>
<div id="results"></div>

<script>
const api = new CropDiseaseWebAPI();

async function predictDisease() {
    const fileInput = document.getElementById('imageInput');
    const languageSelect = document.getElementById('languageSelect');
    const resultsDiv = document.getElementById('results');
    
    if (!fileInput.files[0]) {
        alert('Please select an image');
        return;
    }
    
    resultsDiv.innerHTML = 'Processing...';
    
    const result = await api.predict(fileInput.files[0], languageSelect.value);
    
    if (result.status === 'success') {
        resultsDiv.innerHTML = `
            <h3>Disease: ${result.disease}</h3>
            <p>Confidence: ${(result.confidence * 100).toFixed(1)}%</p>
            <p>Treatment: ${result.treatment}</p>
            <p>Advice: ${result.advice}</p>
        `;
    } else {
        resultsDiv.innerHTML = `<p style="color: red;">Error: ${result.error}</p>`;
    }
}
</script>
*/
```

---

## Framework Integrations

### Django Integration
```python
# views.py
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import requests
import json

@csrf_exempt
@require_http_methods(["POST"])
def predict_plant_disease(request):
    """Django view for plant disease prediction"""
    
    if 'image' not in request.FILES:
        return JsonResponse({'error': 'No image provided'}, status=400)
    
    image_file = request.FILES['image']
    language = request.POST.get('language', 'en')
    
    # Prepare request to AI service
    files = {'file': image_file}
    data = {'language': language}
    
    try:
        response = requests.post(
            'https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict',
            files=files,
            data=data,
            timeout=300
        )
        response.raise_for_status()
        result = response.json()
        
        # Log the prediction (optional)
        # PredictionLog.objects.create(
        #     disease=result.get('disease'),
        #     confidence=result.get('confidence'),
        #     language=language
        # )
        
        return JsonResponse(result)
        
    except requests.exceptions.RequestException as e:
        return JsonResponse({'error': str(e)}, status=500)

# urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('predict/', views.predict_plant_disease, name='predict'),
]
```

### Flask Integration
```python
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

@app.route('/predict', methods=['POST'])
def predict_disease():
    """Flask endpoint for disease prediction"""
    
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    language = request.form.get('language', 'en')
    
    try:
        # Forward request to AI service
        files = {'file': (file.filename, file.stream, file.content_type)}
        data = {'language': language}
        
        response = requests.post(
            'https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict',
            files=files,
            data=data,
            timeout=300
        )
        
        response.raise_for_status()
        return jsonify(response.json())
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    try:
        response = requests.get(
            'https://snyoru--crop-disease-ai-fastapi-app.modal.run/health',
            timeout=30
        )
        return jsonify(response.json())
    except:
        return jsonify({'status': 'unhealthy'}), 503

if __name__ == '__main__':
    app.run(debug=True)
```

---

## Mobile App Examples

### React Native
```javascript
// CropDiseaseService.js
import { Platform } from 'react-native';

class CropDiseaseService {
    constructor() {
        this.baseUrl = 'https://snyoru--crop-disease-ai-fastapi-app.modal.run';
    }
    
    async predictDisease(imageUri, language = 'en') {
        try {
            const formData = new FormData();
            
            // Platform-specific file handling
            const imageFile = {
                uri: imageUri,
                type: 'image/jpeg',
                name: 'plant-image.jpg'
            };
            
            formData.append('file', imageFile);
            formData.append('language', language);
            
            const response = await fetch(`${this.baseUrl}/predict`, {
                method: 'POST',
                body: formData,
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            
            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || 'Prediction failed');
            }
            
            return result;
        } catch (error) {
            throw new Error(`Failed to predict disease: ${error.message}`);
        }
    }
}

export default new CropDiseaseService();

// Usage in component
import React, { useState } from 'react';
import { View, Button, Image, Text, Alert } from 'react-native';
import ImagePicker from 'react-native-image-picker';
import CropDiseaseService from './CropDiseaseService';

const PlantDiseaseScreen = () => {
    const [imageUri, setImageUri] = useState(null);
    const [prediction, setPrediction] = useState(null);
    const [loading, setLoading] = useState(false);
    
    const selectImage = () => {
        ImagePicker.showImagePicker({}, (response) => {
            if (response.uri) {
                setImageUri(response.uri);
                setPrediction(null);
            }
        });
    };
    
    const predictDisease = async () => {
        if (!imageUri) {
            Alert.alert('Error', 'Please select an image first');
            return;
        }
        
        setLoading(true);
        try {
            const result = await CropDiseaseService.predictDisease(imageUri, 'en');
            setPrediction(result);
        } catch (error) {
            Alert.alert('Error', error.message);
        } finally {
            setLoading(false);
        }
    };
    
    return (
        <View style={{ padding: 20 }}>
            <Button title="Select Image" onPress={selectImage} />
            
            {imageUri && (
                <Image 
                    source={{ uri: imageUri }} 
                    style={{ width: 200, height: 200, marginVertical: 20 }}
                />
            )}
            
            <Button 
                title={loading ? "Analyzing..." : "Predict Disease"} 
                onPress={predictDisease}
                disabled={loading || !imageUri}
            />
            
            {prediction && (
                <View style={{ marginTop: 20 }}>
                    <Text>Disease: {prediction.disease}</Text>
                    <Text>Confidence: {(prediction.confidence * 100).toFixed(1)}%</Text>
                    <Text>Treatment: {prediction.treatment}</Text>
                </View>
            )}
        </View>
    );
};

export default PlantDiseaseScreen;
```

---

## Batch Processing

### Python Batch Processor
```python
import os
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests

class BatchProcessor:
    """Process multiple images efficiently"""
    
    def __init__(self, max_workers=3):
        self.base_url = "https://snyoru--crop-disease-ai-fastapi-app.modal.run"
        self.max_workers = max_workers
        self.session = requests.Session()
    
    def process_single_image(self, image_path, language="en"):
        """Process a single image"""
        try:
            with open(image_path, 'rb') as f:
                files = {'file': f}
                data = {'language': language}
                
                response = self.session.post(
                    f"{self.base_url}/predict",
                    files=files,
                    data=data,
                    timeout=300
                )
                response.raise_for_status()
                result = response.json()
                result['image_path'] = str(image_path)
                result['processed_at'] = time.time()
                return result
                
        except Exception as e:
            return {
                'image_path': str(image_path),
                'error': str(e),
                'status': 'error',
                'processed_at': time.time()
            }
    
    def process_directory(self, directory_path, language="en", output_file=None):
        """Process all images in a directory"""
        directory = Path(directory_path)
        image_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
        
        image_files = [
            f for f in directory.rglob('*') 
            if f.suffix.lower() in image_extensions
        ]
        
        print(f"Found {len(image_files)} images to process")
        
        results = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all jobs
            future_to_image = {
                executor.submit(self.process_single_image, image_path, language): image_path
                for image_path in image_files
            }
            
            # Process completed jobs
            for future in as_completed(future_to_image):
                image_path = future_to_image[future]
                try:
                    result = future.result()
                    results.append(result)
                    print(f"Processed: {image_path.name}")
                except Exception as e:
                    print(f"Error processing {image_path.name}: {e}")
        
        # Save results if output file specified
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"Results saved to {output_file}")
        
        return results
    
    def generate_report(self, results):
        """Generate summary report"""
        total_images = len(results)
        successful = len([r for r in results if r.get('status') == 'success'])
        failed = total_images - successful
        
        if successful > 0:
            diseases = [r['disease'] for r in results if r.get('disease')]
            unique_diseases = set(diseases)
            avg_confidence = sum(r['confidence'] for r in results if r.get('confidence')) / successful
        else:
            unique_diseases = set()
            avg_confidence = 0
        
        report = {
            'summary': {
                'total_images': total_images,
                'successful_predictions': successful,
                'failed_predictions': failed,
                'success_rate': f"{(successful/total_images)*100:.1f}%",
                'unique_diseases_detected': len(unique_diseases),
                'average_confidence': f"{avg_confidence:.3f}"
            },
            'diseases_detected': list(unique_diseases),
            'detailed_results': results
        }
        
        return report

# Usage
if __name__ == "__main__":
    processor = BatchProcessor(max_workers=5)
    
    # Process a directory
    results = processor.process_directory(
        "path/to/plant/images",
        language="en",
        output_file="batch_results.json"
    )
    
    # Generate report
    report = processor.generate_report(results)
    print("\nBatch Processing Report:")
    print(json.dumps(report['summary'], indent=2))
```

---

## Error Handling Patterns

### Robust Error Handling
```python
import requests
import time
from typing import Dict, Optional

class RobustCropDiseaseClient:
    """Client with comprehensive error handling and retry logic"""
    
    def __init__(self, base_url: str, max_retries: int = 3):
        self.base_url = base_url
        self.max_retries = max_retries
        self.session = requests.Session()
    
    def predict_with_retry(self, image_path: str, language: str = "en") -> Dict:
        """Predict with automatic retry on failure"""
        last_error = None
        
        for attempt in range(self.max_retries):
            try:
                return self._predict_single(image_path, language)
            except requests.exceptions.Timeout as e:
                last_error = f"Timeout on attempt {attempt + 1}: {e}"
                if attempt < self.max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    print(f"Timeout, retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
            except requests.exceptions.ConnectionError as e:
                last_error = f"Connection error on attempt {attempt + 1}: {e}"
                if attempt < self.max_retries - 1:
                    print(f"Connection error, retrying in 5 seconds...")
                    time.sleep(5)
            except requests.exceptions.RequestException as e:
                last_error = f"Request error: {e}"
                break  # Don't retry for other request errors
            except Exception as e:
                last_error = f"Unexpected error: {e}"
                break
        
        return {"error": last_error, "status": "error"}
    
    def _predict_single(self, image_path: str, language: str) -> Dict:
        """Single prediction attempt"""
        with open(image_path, 'rb') as f:
            files = {'file': f}
            data = {'language': language}
            
            response = self.session.post(
                f"{self.base_url}/predict",
                files=files,
                data=data,
                timeout=300
            )
            response.raise_for_status()
            return response.json()
    
    def validate_response(self, response: Dict) -> bool:
        """Validate API response format"""
        required_fields = ['disease', 'confidence', 'treatment', 'status']
        return all(field in response for field in required_fields)

# Usage with error handling
client = RobustCropDiseaseClient(
    "https://snyoru--crop-disease-ai-fastapi-app.modal.run",
    max_retries=3
)

result = client.predict_with_retry("plant-image.jpg", "en")

if result.get('status') == 'success':
    if client.validate_response(result):
        print(f"Disease detected: {result['disease']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Treatment: {result['treatment']}")
    else:
        print("Warning: Invalid response format")
else:
    print(f"Prediction failed: {result.get('error')}")
```

---

These examples provide comprehensive integration patterns for the Crop Disease AI Service across different platforms and use cases. Choose the appropriate example based on your specific requirements and technical stack.
