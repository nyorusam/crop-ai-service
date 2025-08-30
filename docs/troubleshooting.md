# 🔧 Troubleshooting Guide

This guide helps you resolve common issues when using the Crop Disease AI Service.

## Table of Contents

1. [Common Issues](#common-issues)
2. [Error Messages](#error-messages)
3. [Performance Issues](#performance-issues)
4. [Image Quality Problems](#image-quality-problems)
5. [API Integration Issues](#api-integration-issues)
6. [Debugging Tips](#debugging-tips)

---

## Common Issues

### Issue: "File must be an image" Error

**Symptoms**: Receiving error message when uploading a valid image file.

**Causes**:
- File extension not recognized
- Corrupted image file
- Incorrect MIME type

**Solutions**:
```bash
# Check file type
file plant-image.jpg
# Should output: JPEG image data

# Convert image if needed
convert plant-image.bmp plant-image.jpg

# Verify with cURL
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@plant-image.jpg" \
  -F "language=en" \
  -v  # Verbose output for debugging
```

**Supported formats**: JPEG, PNG, WebP (case-insensitive)

---

### Issue: Request Timeout

**Symptoms**: Requests taking longer than expected or timing out.

**Causes**:
- Large image files (>10MB)
- Cold start (first request after idle period)
- Network connectivity issues
- Server overload

**Solutions**:
```python
import requests

# Increase timeout
response = requests.post(
    url,
    files=files,
    data=data,
    timeout=600  # 10 minutes
)

# Reduce image size
from PIL import Image

def resize_image(image_path, max_size=1024):
    with Image.open(image_path) as img:
        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
        img.save(f"resized_{image_path}")
        return f"resized_{image_path}"

# Usage
resized_path = resize_image("large-image.jpg")
# Now use resized_path for prediction
```

---

### Issue: Low Confidence Scores

**Symptoms**: Consistently receiving confidence scores below 0.6.

**Causes**:
- Poor image quality
- Images of non-plant subjects
- Unusual lighting conditions
- Disease not in training dataset

**Solutions**:
1. **Image Quality Checklist**:
   - ✅ Clear, focused image
   - ✅ Good lighting (natural light preferred)
   - ✅ Single leaf or plant part
   - ✅ Disease symptoms clearly visible
   - ✅ Minimal background clutter

2. **Image Preprocessing**:
```python
from PIL import Image, ImageEnhance

def enhance_image(image_path):
    with Image.open(image_path) as img:
        # Convert to RGB if needed
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Enhance contrast
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.2)
        
        # Enhance sharpness
        enhancer = ImageEnhance.Sharpness(img)
        img = enhancer.enhance(1.1)
        
        # Resize to optimal size
        img.thumbnail((800, 800), Image.Resampling.LANCZOS)
        
        enhanced_path = f"enhanced_{image_path}"
        img.save(enhanced_path, quality=95)
        return enhanced_path

# Usage
enhanced_image = enhance_image("low-quality.jpg")
```

---

### Issue: Incorrect Language Response

**Symptoms**: Receiving English response when requesting Swahili, or poor translation quality.

**Causes**:
- UlizaLlama3 model not loaded
- Fallback to template mode
- Network issues during translation

**Solutions**:
1. **Check Service Health**:
```bash
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"
```

2. **Verify Language Parameter**:
```python
# Correct usage
data = {'language': 'sw'}  # Not 'swahili' or 'sw-KE'

# Test both languages
for lang in ['en', 'sw']:
    result = predict_disease("image.jpg", lang)
    print(f"{lang}: {result['advice'][:100]}...")
```

3. **Template Fallback Quality**:
   - If UlizaLlama3 is unavailable, the service uses enhanced templates
   - Templates provide good quality but less contextual advice

---

## Error Messages

### "Error processing image: Invalid image format"

**Fix**: Ensure image is in JPEG, PNG, or WebP format
```bash
# Convert format
convert image.bmp image.jpg
```

### "Language must be 'en' or 'sw'"

**Fix**: Use correct language codes
```python
# Correct
language = "en"  # or "sw"

# Incorrect
language = "english"  # ❌
language = "swahili"  # ❌
language = "sw-KE"    # ❌
```

### "Empty image file"

**Fix**: Verify file is not corrupted and has content
```bash
# Check file size
ls -la image.jpg

# Verify image can be opened
identify image.jpg
```

### "Request timeout"

**Fix**: Implement retry logic with exponential backoff
```python
import time
import requests

def predict_with_retry(image_path, language, max_retries=3):
    for attempt in range(max_retries):
        try:
            # Your prediction code here
            return result
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"Timeout, retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
```

---

## Performance Issues

### Slow First Request (Cold Start)

**Symptoms**: First request takes 30+ seconds, subsequent requests are fast.

**Explanation**: Models need to load into memory on first request.

**Solutions**:
1. **Warm-up Request**:
```python
def warm_up_service():
    """Send a small test request to warm up the service"""
    try:
        response = requests.get(
            "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health",
            timeout=30
        )
        print("Service warmed up successfully")
    except:
        print("Failed to warm up service")

# Call before main processing
warm_up_service()
```

2. **Batch Processing**: Group multiple predictions together
3. **Async Processing**: Use async clients for better performance

### High Memory Usage

**Symptoms**: Out of memory errors or slow processing.

**Solutions**:
```python
# Process images in smaller batches
def process_in_batches(image_paths, batch_size=5):
    results = []
    for i in range(0, len(image_paths), batch_size):
        batch = image_paths[i:i + batch_size]
        batch_results = [predict_disease(img) for img in batch]
        results.extend(batch_results)
        time.sleep(1)  # Brief pause between batches
    return results

# Resize large images before sending
def resize_for_api(image_path, max_size=1024):
    with Image.open(image_path) as img:
        if max(img.size) > max_size:
            ratio = max_size / max(img.size)
            new_size = tuple(int(dim * ratio) for dim in img.size)
            img = img.resize(new_size, Image.Resampling.LANCZOS)
            resized_path = f"resized_{image_path}"
            img.save(resized_path, optimize=True, quality=85)
            return resized_path
    return image_path
```

---

## Image Quality Problems

### Poor Disease Detection

**Symptoms**: Healthy plants classified as diseased, or wrong disease identified.

**Image Quality Checklist**:
- ✅ **Focus**: Image should be sharp and in focus
- ✅ **Lighting**: Even, natural lighting preferred
- ✅ **Subject**: Single leaf or plant part fills most of frame
- ✅ **Background**: Minimal distracting background
- ✅ **Symptoms**: Disease symptoms clearly visible
- ✅ **Angle**: Perpendicular to leaf surface when possible

**Image Capture Best Practices**:
```python
def validate_image_quality(image_path):
    """Basic image quality validation"""
    with Image.open(image_path) as img:
        width, height = img.size
        
        # Check minimum resolution
        if width < 224 or height < 224:
            return False, "Image too small (minimum 224x224)"
        
        # Check file size (approximate quality indicator)
        file_size = os.path.getsize(image_path)
        if file_size < 10000:  # Less than 10KB
            return False, "Image file too small, likely poor quality"
        
        # Check if image is mostly one color (might be corrupted)
        colors = img.getcolors(maxcolors=256*256*256)
        if colors and len(colors) < 10:
            return False, "Image appears to have very few colors"
        
        return True, "Image quality acceptable"

# Usage
is_valid, message = validate_image_quality("plant-image.jpg")
print(f"Quality check: {message}")
```

### Lighting Issues

**Problems**:
- Overexposed (too bright)
- Underexposed (too dark)
- Harsh shadows
- Mixed lighting sources

**Solutions**:
```python
from PIL import Image, ImageEnhance, ImageStat

def analyze_brightness(image_path):
    """Analyze image brightness"""
    with Image.open(image_path) as img:
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        stat = ImageStat.Stat(img)
        mean_brightness = sum(stat.mean) / len(stat.mean)
        
        if mean_brightness < 50:
            return "too_dark"
        elif mean_brightness > 200:
            return "too_bright"
        else:
            return "good"

def auto_adjust_brightness(image_path):
    """Automatically adjust image brightness"""
    brightness_level = analyze_brightness(image_path)
    
    if brightness_level == "good":
        return image_path
    
    with Image.open(image_path) as img:
        if brightness_level == "too_dark":
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(1.3)  # Increase brightness
        elif brightness_level == "too_bright":
            enhancer = ImageEnhance.Brightness(img)
            img = enhancer.enhance(0.8)  # Decrease brightness
        
        adjusted_path = f"adjusted_{image_path}"
        img.save(adjusted_path)
        return adjusted_path

# Usage
adjusted_image = auto_adjust_brightness("plant-image.jpg")
```

---

## API Integration Issues

### CORS Errors (Browser)

**Symptoms**: CORS policy errors in browser console.

**Solution**: The API includes CORS headers, but ensure you're making requests correctly:
```javascript
// Correct way to make request from browser
const formData = new FormData();
formData.append('file', fileInput.files[0]);
formData.append('language', 'en');

fetch('https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict', {
    method: 'POST',
    body: formData
    // Don't set Content-Type header manually for FormData
})
.then(response => response.json())
.then(data => console.log(data));
```

### SSL Certificate Issues

**Symptoms**: SSL certificate verification errors.

**Solutions**:
```python
# For development only - disable SSL verification
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

response = requests.post(url, files=files, data=data, verify=False)

# Better solution - update certificates
# On Ubuntu/Debian:
# sudo apt-get update && sudo apt-get install ca-certificates

# On macOS:
# /Applications/Python\ 3.x/Install\ Certificates.command
```

### Authentication Issues

**Symptoms**: Unauthorized or authentication errors.

**Note**: The current API doesn't require authentication, but if you're getting auth errors:

```python
# If implementing custom authentication
headers = {
    'Authorization': 'Bearer your-token-here',
    'User-Agent': 'YourApp/1.0.0'
}

response = requests.post(url, files=files, data=data, headers=headers)
```

---

## Debugging Tips

### Enable Verbose Logging

```python
import logging
import requests

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

# For requests library
import http.client as http_client
http_client.HTTPConnection.debuglevel = 1
```

### Test with cURL First

Before implementing in code, test with cURL:
```bash
# Basic test
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health" -v

# Prediction test with verbose output
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-image.jpg" \
  -F "language=en" \
  -v \
  --max-time 600
```

### Monitor Response Times

```python
import time
import requests

def timed_request(image_path, language="en"):
    start_time = time.time()
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': f}
            data = {'language': language}
            
            response = requests.post(url, files=files, data=data, timeout=300)
            response.raise_for_status()
            
            end_time = time.time()
            duration = end_time - start_time
            
            result = response.json()
            result['response_time'] = duration
            
            print(f"Request completed in {duration:.2f} seconds")
            return result
            
    except Exception as e:
        end_time = time.time()
        duration = end_time - start_time
        print(f"Request failed after {duration:.2f} seconds: {e}")
        return {"error": str(e), "response_time": duration}
```

### Validate API Responses

```python
def validate_prediction_response(response):
    """Validate API response structure"""
    required_fields = {
        'disease': str,
        'confidence': (int, float),
        'treatment': str,
        'description': str,
        'prevention': str,
        'advice': str,
        'status': str,
        'language': str
    }
    
    missing_fields = []
    type_errors = []
    
    for field, expected_type in required_fields.items():
        if field not in response:
            missing_fields.append(field)
        elif not isinstance(response[field], expected_type):
            type_errors.append(f"{field}: expected {expected_type}, got {type(response[field])}")
    
    if missing_fields:
        print(f"Missing fields: {missing_fields}")
    
    if type_errors:
        print(f"Type errors: {type_errors}")
    
    return len(missing_fields) == 0 and len(type_errors) == 0

# Usage
result = predict_disease("image.jpg")
is_valid = validate_prediction_response(result)
print(f"Response valid: {is_valid}")
```

---

## Getting Help

If you're still experiencing issues:

1. **Check Service Status**: Visit the health endpoint to verify service availability
2. **Review Error Messages**: Look for specific error details in the response
3. **Test with Known Good Images**: Use the provided test images to verify basic functionality
4. **Check Network Connectivity**: Ensure you can reach the API endpoint
5. **Review Image Quality**: Follow the image quality guidelines above

### Contact Information

- **API Documentation**: Check `/docs` endpoint for interactive API documentation
- **Health Status**: Monitor `/health` endpoint for service status
- **Test Images**: Use images from `test-assets/` folder for testing

### Useful Debug Commands

```bash
# Test connectivity
ping snyoru--crop-disease-ai-fastapi-app.modal.run

# Check service health
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"

# Validate image file
file test-image.jpg
identify test-image.jpg

# Test with minimal example
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@test-assets/images.jpg" \
  -F "language=en" \
  --max-time 600 \
  -v
```
