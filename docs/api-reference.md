# 📡 API Reference

## Base Information

- **Base URL**: `https://snyoru--crop-disease-ai-fastapi-app.modal.run`
- **API Version**: 3.0.0
- **Content-Type**: `application/json` (responses), `multipart/form-data` (requests)

---

## Endpoints

### GET `/`

**Description**: Service information and metadata

**Parameters**: None

**Response**:
```json
{
  "service": "Crop Disease AI",
  "version": "3.0.0",
  "status": "running",
  "model": "UlizaLlama3-8B",
  "endpoints": {
    "health": "/health",
    "predict": "/predict"
  }
}
```

**cURL Example**:
```bash
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/"
```

---

### GET `/health`

**Description**: Service health check with system information

**Parameters**: None

**Response**:
```json
{
  "status": "healthy",
  "service": "Crop Disease AI",
  "version": "3.0.0",
  "gpu_enabled": true,
  "model": "UlizaLlama3-8B multilingual",
  "message": "Service is running on Modal H100 GPU"
}
```

**Response Fields**:
- `status` (string): Health status ("healthy", "degraded", "down")
- `service` (string): Service name
- `version` (string): API version
- `gpu_enabled` (boolean): Whether GPU acceleration is available
- `model` (string): AI model information
- `message` (string): Additional status information

**cURL Example**:
```bash
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"
```

---

### POST `/predict`

**Description**: Predict plant disease from uploaded image with multilingual advice

**Content-Type**: `multipart/form-data`

**Parameters**:

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| `file` | File | Yes | Plant leaf image (JPEG, PNG, WebP) | `plant-leaf.jpg` |
| `language` | String | No | Response language (`en` or `sw`) | `en` |

**File Constraints**:
- **Supported formats**: JPEG, PNG, WebP
- **Maximum size**: 10MB
- **Recommended resolution**: 224x224 pixels minimum

**Success Response** (HTTP 200):
```json
{
  "disease": "Pepper,_bell___Bacterial_spot",
  "confidence": 0.836,
  "treatment": "Apply copper-based bactericide, remove infected plants",
  "description": "Bacterial disease causing dark spots on leaves and fruit",
  "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
  "advice": "Your plant has Bell Pepper With Bacterial Spot...",
  "status": "success",
  "language": "en"
}
```

**Response Fields**:
- `disease` (string): Predicted disease name
- `confidence` (float): Confidence score (0.0-1.0)
- `treatment` (string): Recommended treatment
- `description` (string): Disease description
- `prevention` (string): Prevention strategies
- `advice` (string): Detailed advice in requested language
- `status` (string): Response status ("success" or "error")
- `language` (string): Response language ("en" or "sw")

**Error Response** (HTTP 400/500):
```json
{
  "error": "Error processing image: Invalid image format",
  "status": "error"
}
```

**cURL Examples**:

English Response:
```bash
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@plant-image.jpg" \
  -F "language=en"
```

Swahili Response:
```bash
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@plant-image.jpg" \
  -F "language=sw"
```

---

## Error Codes

### HTTP Status Codes

| Code | Status | Description |
|------|--------|-------------|
| 200 | OK | Successful request |
| 400 | Bad Request | Invalid parameters or file format |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server processing error |

### Error Response Format

All errors return a JSON object with:
```json
{
  "error": "Description of the error",
  "status": "error"
}
```

### Common Errors

| Error | Cause | Solution |
|-------|-------|----------|
| "File must be an image" | Invalid file type | Use JPEG, PNG, or WebP format |
| "Language must be 'en' or 'sw'" | Invalid language code | Use 'en' for English or 'sw' for Swahili |
| "Empty image file" | File is corrupted or empty | Upload a valid image file |
| "Error processing image" | Internal processing error | Try again or contact support |

---

## Rate Limiting

- **Auto-scaling**: Service automatically scales based on demand
- **Timeout**: Requests timeout after 5 minutes
- **Concurrent requests**: No hard limit, but performance may vary

---

## Data Privacy

- **Image storage**: Images are not permanently stored
- **Processing**: Images processed in-memory only
- **Logs**: Only metadata logged (no image content)
- **Compliance**: GDPR-compliant processing

---

## Model Information

### Disease Classification Model
- **Model ID**: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`
- **Architecture**: MobileNetV2
- **Input size**: 224x224 RGB
- **Classes**: 39+ plant diseases
- **Accuracy**: ~85-90% on test data

### Language Model
- **Model ID**: `Jacaranda/UlizaLlama3`
- **Parameters**: 8 billion
- **Languages**: English, Swahili
- **Use case**: Agricultural advice generation

---

## SDK Examples

### Python SDK Example
```python
import requests
from pathlib import Path

class CropDiseaseAPI:
    def __init__(self, base_url="https://snyoru--crop-disease-ai-fastapi-app.modal.run"):
        self.base_url = base_url
    
    def predict(self, image_path, language="en"):
        """Predict plant disease from image"""
        with open(image_path, 'rb') as f:
            files = {'file': f}
            data = {'language': language}
            
            response = requests.post(
                f"{self.base_url}/predict",
                files=files,
                data=data,
                timeout=300
            )
            
            return response.json()
    
    def health_check(self):
        """Check service health"""
        response = requests.get(f"{self.base_url}/health")
        return response.json()

# Usage
api = CropDiseaseAPI()
result = api.predict("plant-image.jpg", "sw")
print(result)
```

### JavaScript SDK Example
```javascript
class CropDiseaseAPI {
    constructor(baseUrl = "https://snyoru--crop-disease-ai-fastapi-app.modal.run") {
        this.baseUrl = baseUrl;
    }
    
    async predict(imageFile, language = "en") {
        const formData = new FormData();
        formData.append('file', imageFile);
        formData.append('language', language);
        
        const response = await fetch(`${this.baseUrl}/predict`, {
            method: 'POST',
            body: formData
        });
        
        return await response.json();
    }
    
    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/health`);
        return await response.json();
    }
}

// Usage
const api = new CropDiseaseAPI();
const fileInput = document.getElementById('image-upload');
const result = await api.predict(fileInput.files[0], 'en');
console.log(result);
```

---

## Webhook Support

Currently not supported. Consider implementing webhooks for:
- Batch processing notifications
- Model update notifications
- System health alerts

---

## Versioning

- **Current Version**: 3.0.0
- **Versioning Scheme**: Semantic versioning (MAJOR.MINOR.PATCH)
- **Backward Compatibility**: Maintained for minor versions
- **Deprecation Notice**: 30 days notice for breaking changes

---

## OpenAPI Schema

The complete OpenAPI 3.0 schema is available at:
```
https://snyoru--crop-disease-ai-fastapi-app.modal.run/docs
```

Interactive API documentation:
```
https://snyoru--crop-disease-ai-fastapi-app.modal.run/redoc
```
