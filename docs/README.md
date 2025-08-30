# 🌱 Crop Disease AI Service - API Documentation

## Overview

The Crop Disease AI Service is a FastAPI-based application that provides intelligent crop disease detection and multilingual treatment recommendations. The service uses advanced AI models including UlizaLlama3 for Swahili translation and a specialized plant disease classifier.

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [API Endpoints](#api-endpoints)
3. [Authentication](#authentication)
4. [Request/Response Examples](#requestresponse-examples)
5. [Error Handling](#error-handling)
6. [Model Information](#model-information)
7. [Testing](#testing)
8. [Deployment](#deployment)

## 🚀 Quick Start

### Base URL
```
https://snyoru--crop-disease-ai-fastapi-app.modal.run
```

### Health Check
```bash
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"
```

### Simple Prediction
```bash
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@path/to/plant-image.jpg" \
  -F "language=en"
```

## 📡 API Endpoints

### 1. Root Endpoint
- **URL**: `/`
- **Method**: `GET`
- **Description**: Service information and available endpoints
- **Response**: Service metadata

### 2. Health Check
- **URL**: `/health`
- **Method**: `GET`
- **Description**: Service health status and system information
- **Response**: Health status, GPU info, model details

### 3. Disease Prediction
- **URL**: `/predict`
- **Method**: `POST`
- **Description**: Detect plant diseases from uploaded images
- **Content-Type**: `multipart/form-data`
- **Parameters**:
  - `file` (required): Plant leaf image (JPEG, PNG, WebP)
  - `language` (optional): Response language (`en` or `sw`, default: `en`)

## 🔐 Authentication

The service currently runs as a public API with no authentication required. However, it includes:

- **Rate Limiting**: Automatic scaling based on demand
- **File Validation**: Image type and size validation
- **Input Sanitization**: Secure file handling

## 📝 Request/Response Examples

### Successful English Response
```json
{
  "disease": "Pepper,_bell___Bacterial_spot",
  "confidence": 0.836,
  "treatment": "Apply copper-based bactericide, remove infected plants",
  "description": "Bacterial disease causing dark spots on leaves and fruit",
  "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
  "advice": "Your plant has Bell Pepper With Bacterial Spot, a bacterial infection. Apply copper-based bactericide, remove infected plants Key steps: 1) Remove affected leaves immediately, 2) Apply copper-based bactericide, 3) Improve air circulation, 4) Avoid overhead watering, 5) Disinfect tools between plants. Monitor closely and remove any new infected parts promptly.",
  "status": "success",
  "language": "en"
}
```

### Successful Swahili Response
```json
{
  "disease": "Pepper,_bell___Bacterial_spot",
  "confidence": 0.836,
  "treatment": "Apply copper-based bactericide, remove infected plants",
  "description": "Bacterial disease causing dark spots on leaves and fruit",
  "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
  "advice": "Mmea wako una maambukizi ya bakteria ya Bell Pepper Bacterial Spot. Hatua za haraka: 1) Ondoa majani yaliyoathiriwa mara moja, 2) Tumia dawa ya chuma dhidi ya bakteria (copper bactericide), 3) Boresha mzunguko wa hewa kwa kukata matawi, 4) Mwagilia ardhini, si juu ya majani, 5) Safisha vifaa vyako kwa pombe (alcohol) baada ya kutumia. Fuatilia kila siku na uone mabadiliko.",
  "status": "success",
  "language": "sw"
}
```

### Error Response
```json
{
  "error": "Error processing image: Invalid image format",
  "status": "error"
}
```

## ⚠️ Error Handling

### HTTP Status Codes
- `200`: Success
- `400`: Bad Request (invalid file, language, etc.)
- `500`: Internal Server Error
- `422`: Validation Error

### Common Error Scenarios
1. **Invalid Image Format**: Only JPEG, PNG, WebP supported
2. **File Too Large**: Maximum 10MB file size
3. **Invalid Language**: Only `en` and `sw` supported
4. **Empty File**: File must contain valid image data

## 🤖 Model Information

### Disease Classifier
- **Model**: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`
- **Type**: MobileNetV2-based image classification
- **Input**: 224x224 RGB images
- **Output**: Disease classification with confidence score

### Language Model
- **Model**: `Jacaranda/UlizaLlama3`
- **Type**: Large Language Model (8B parameters)
- **Languages**: English, Swahili (Kiswahili)
- **Purpose**: Generate culturally appropriate agricultural advice

### Supported Diseases
The system can detect 39+ plant diseases including:
- Bacterial infections (bacterial spot, blight)
- Fungal diseases (early blight, late blight, black rot)
- Viral infections
- Nutrient deficiencies
- Healthy plant detection

## 🧪 Testing

### Manual Testing
Use the provided cURL commands or test with any HTTP client:

```bash
# Test health endpoint
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"

# Test prediction with English response
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-assets/images.jpg" \
  -F "language=en"

# Test prediction with Swahili response
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-assets/images1.jpg" \
  -F "language=sw"
```

### Automated Testing
Run the test suite:
```bash
python test_modal_api.py
```

## 🚀 Deployment

### Platform
- **Infrastructure**: Modal Labs
- **GPU**: NVIDIA H100 (96GB VRAM)
- **Memory**: 96GB RAM
- **Scaling**: Auto-scaling based on demand
- **Storage**: Persistent model caching

### Environment Variables
- `HUGGINGFACE_TOKEN`: Required for accessing gated models
- Model cache persisted to Modal Volume for faster startup

### Deployment Command
```bash
modal deploy modal_app.py
```

## 📊 Performance

### Typical Response Times
- **Health Check**: <100ms
- **Disease Prediction**: 2-5 seconds (first request may take longer)
- **Model Loading**: ~5-10 minutes (only on first deployment)

### Confidence Thresholds
- **High Confidence**: >0.8 (reliable prediction)
- **Medium Confidence**: 0.6-0.8 (good prediction)
- **Low Confidence**: <0.6 (classified as "healthy")

## 🌍 Multilingual Support

### Supported Languages
- **English** (`en`): Full support with technical terminology
- **Swahili** (`sw`): Culturally appropriate agricultural advice

### Translation Quality
- Uses UlizaLlama3 for high-quality Swahili translations
- Fallback to enhanced templates if LLM unavailable
- Context-aware agricultural terminology

## 📱 Integration Examples

### JavaScript/Node.js
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'en');

const response = await fetch('https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict', {
  method: 'POST',
  body: formData
});

const result = await response.json();
console.log(result);
```

### Python
```python
import requests

with open('plant-image.jpg', 'rb') as f:
    files = {'file': f}
    data = {'language': 'sw'}
    
    response = requests.post(
        'https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict',
        files=files,
        data=data
    )
    
result = response.json()
print(result)
```

### cURL
```bash
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@plant-image.jpg" \
  -F "language=en" \
  -H "Accept: application/json"
```

## 🔍 API Schema

For detailed API schema and validation rules, see:
- [`schema.py`](../schema.py) - Complete Pydantic models
- [API Reference](api-reference.md) - Detailed endpoint documentation
- [Examples](examples.md) - More usage examples

## 📞 Support

For technical support or questions:
- Check the [FAQ](faq.md)
- Review [Common Issues](troubleshooting.md)
- File an issue in the project repository

---

**Version**: 3.0.0  
**Last Updated**: August 30, 2025  
**Maintained By**: Crop Disease AI Team
