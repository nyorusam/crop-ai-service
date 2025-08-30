"""
API Schema definitions for Crop Disease AI Service

This file contains all the request/response models and validation schemas
for the FastAPI-based crop disease detection service.
"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum

# ==========================================
# ENUMS
# ==========================================

class LanguageCode(str, Enum):
    """Supported language codes"""
    ENGLISH = "en"
    SWAHILI = "sw"

class ServiceStatus(str, Enum):
    """Service status values"""
    SUCCESS = "success"
    ERROR = "error"
    HEALTHY = "healthy"
    RUNNING = "running"

# ==========================================
# REQUEST MODELS
# ==========================================

class PredictRequest(BaseModel):
    """
    Request model for disease prediction
    Note: In actual API, this is sent as multipart/form-data
    """
    file: bytes = Field(..., description="Plant leaf image file (binary)")
    language: LanguageCode = Field(
        default=LanguageCode.ENGLISH,
        description="Response language: 'en' for English, 'sw' for Swahili"
    )

    class Config:
        schema_extra = {
            "example": {
                "file": "<binary_image_data>",
                "language": "en"
            }
        }

# ==========================================
# RESPONSE MODELS
# ==========================================

class DiseaseInfo(BaseModel):
    """Disease information from treatment database"""
    treatment: str = Field(..., description="Recommended treatment for the disease")
    description: str = Field(..., description="Description of the disease")
    prevention: str = Field(..., description="Prevention strategies")

class PredictSuccessResponse(BaseModel):
    """Successful prediction response"""
    disease: str = Field(..., description="Predicted disease name")
    confidence: float = Field(
        ..., 
        ge=0.0, 
        le=1.0, 
        description="Confidence score between 0.0 and 1.0"
    )
    treatment: str = Field(..., description="Treatment recommendation")
    description: str = Field(..., description="Disease description")
    prevention: str = Field(..., description="Prevention advice")
    advice: str = Field(
        ..., 
        description="Expert farming advice in requested language (UlizaLlama3 or templates)"
    )
    status: ServiceStatus = Field(default=ServiceStatus.SUCCESS)
    language: LanguageCode = Field(..., description="Response language")

    class Config:
        schema_extra = {
            "example": {
                "disease": "Pepper,_bell___Bacterial_spot",
                "confidence": 0.836,
                "treatment": "Apply copper-based bactericide, remove infected plants",
                "description": "Bacterial disease causing dark spots on leaves and fruit",
                "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
                "advice": "Your plant has Bell Pepper With Bacterial Spot, a bacterial infection...",
                "status": "success",
                "language": "en"
            }
        }

class PredictErrorResponse(BaseModel):
    """Error response for prediction failures"""
    error: str = Field(..., description="Error message describing what went wrong")
    status: ServiceStatus = Field(default=ServiceStatus.ERROR)

    class Config:
        schema_extra = {
            "example": {
                "error": "Error processing image: Invalid image format",
                "status": "error"
            }
        }

class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(default="healthy", description="Service health status")
    service: str = Field(default="Crop Disease AI", description="Service name")
    version: str = Field(default="3.0.0", description="Service version")
    gpu_enabled: bool = Field(default=True, description="Whether GPU is available")
    model: str = Field(
        default="UlizaLlama3-8B multilingual", 
        description="AI model being used"
    )
    message: str = Field(
        default="Service is running on Modal H100 GPU",
        description="Status message"
    )

    class Config:
        schema_extra = {
            "example": {
                "status": "healthy",
                "service": "Crop Disease AI",
                "version": "3.0.0",
                "gpu_enabled": True,
                "model": "UlizaLlama3-8B multilingual",
                "message": "Service is running on Modal H100 GPU"
            }
        }

class ServiceInfoResponse(BaseModel):
    """Root endpoint service information"""
    service: str = Field(default="Crop Disease AI", description="Service name")
    version: str = Field(default="3.0.0", description="Service version")
    status: str = Field(default="running", description="Service status")
    model: str = Field(default="UlizaLlama3-8B", description="AI model name")
    endpoints: Dict[str, str] = Field(
        default={
            "health": "/health",
            "predict": "/predict"
        },
        description="Available API endpoints"
    )

    class Config:
        schema_extra = {
            "example": {
                "service": "Crop Disease AI",
                "version": "3.0.0",
                "status": "running",
                "model": "UlizaLlama3-8B",
                "endpoints": {
                    "health": "/health",
                    "predict": "/predict"
                }
            }
        }

# ==========================================
# DISEASE TREATMENT DATABASE SCHEMA
# ==========================================

class TreatmentInfo(BaseModel):
    """Treatment information for a specific disease"""
    treatment: str = Field(..., description="Treatment instructions")
    description: str = Field(..., description="Disease description")
    prevention: str = Field(..., description="Prevention strategies")

class DiseaseTreatmentDatabase(BaseModel):
    """Complete disease treatment database structure"""
    treatments: Dict[str, TreatmentInfo] = Field(
        ...,
        description="Disease name to treatment information mapping"
    )

    class Config:
        schema_extra = {
            "example": {
                "treatments": {
                    "healthy": {
                        "treatment": "Continue good care practices. Your plant looks healthy!",
                        "description": "Plant appears to be in good health with no visible diseases",
                        "prevention": "Maintain proper watering, nutrition, and monitor regularly"
                    },
                    "Pepper,_bell___Bacterial_spot": {
                        "treatment": "Apply copper-based bactericide, remove infected plants",
                        "description": "Bacterial disease causing dark spots on leaves and fruit",
                        "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation"
                    }
                }
            }
        }

# ==========================================
# HTTP ERROR SCHEMAS
# ==========================================

class HTTPValidationError(BaseModel):
    """Validation error response"""
    detail: List[Dict[str, Any]] = Field(..., description="Validation error details")

    class Config:
        schema_extra = {
            "example": {
                "detail": [
                    {
                        "loc": ["body", "language"],
                        "msg": "value is not a valid enumeration member",
                        "type": "type_error.enum"
                    }
                ]
            }
        }

class HTTPError(BaseModel):
    """Generic HTTP error response"""
    detail: str = Field(..., description="Error message")

    class Config:
        schema_extra = {
            "example": {
                "detail": "Language must be 'en' (English) or 'sw' (Swahili)"
            }
        }

# ==========================================
# API CONSTANTS
# ==========================================

class APIConstants:
    """API configuration constants"""
    
    # Service Information
    SERVICE_NAME = "Crop Disease AI"
    SERVICE_VERSION = "3.0.0"
    SERVICE_DESCRIPTION = "AI-powered crop disease detection with UlizaLlama3 multilingual support"
    
    # Model Information
    AI_MODEL = "UlizaLlama3-8B"
    CLASSIFIER_MODEL = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
    
    # API Limits
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    SUPPORTED_IMAGE_TYPES = ["image/jpeg", "image/png", "image/jpg", "image/webp"]
    
    # Response Languages
    SUPPORTED_LANGUAGES = ["en", "sw"]
    DEFAULT_LANGUAGE = "en"
    
    # Confidence Thresholds
    MIN_CONFIDENCE_THRESHOLD = 0.6
    
    # Endpoints
    ENDPOINTS = {
        "root": "/",
        "health": "/health",
        "predict": "/predict"
    }

# ==========================================
# EXAMPLE RESPONSES
# ==========================================

class ExampleResponses:
    """Example responses for documentation"""
    
    PREDICT_SUCCESS_ENGLISH = {
        "disease": "Pepper,_bell___Bacterial_spot",
        "confidence": 0.836,
        "treatment": "Apply copper-based bactericide, remove infected plants",
        "description": "Bacterial disease causing dark spots on leaves and fruit",
        "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
        "advice": "Your plant has Bell Pepper With Bacterial Spot, a bacterial infection. Apply copper-based bactericide, remove infected plants Key steps: 1) Remove affected leaves immediately, 2) Apply copper-based bactericide, 3) Improve air circulation, 4) Avoid overhead watering, 5) Disinfect tools between plants. Monitor closely and remove any new infected parts promptly.",
        "status": "success",
        "language": "en"
    }
    
    PREDICT_SUCCESS_SWAHILI = {
        "disease": "Pepper,_bell___Bacterial_spot",
        "confidence": 0.836,
        "treatment": "Apply copper-based bactericide, remove infected plants",
        "description": "Bacterial disease causing dark spots on leaves and fruit",
        "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation",
        "advice": "Mmea wako una maambukizi ya bakteria ya Bell Pepper Bacterial Spot. Hatua za haraka: 1) Ondoa majani yaliyoathiriwa mara moja, 2) Tumia dawa ya chuma dhidi ya bakteria (copper bactericide), 3) Boresha mzunguko wa hewa kwa kukata matawi, 4) Mwagilia ardhini, si juu ya majani, 5) Safisha vifaa vyako kwa pombe (alcohol) baada ya kutumia. Fuatilia kila siku na uone mabadiliko.",
        "status": "success",
        "language": "sw"
    }
    
    PREDICT_ERROR = {
        "error": "Error processing image: Invalid image format",
        "status": "error"
    }
    
    HEALTH_CHECK = {
        "status": "healthy",
        "service": "Crop Disease AI",
        "version": "3.0.0",
        "gpu_enabled": True,
        "model": "UlizaLlama3-8B multilingual",
        "message": "Service is running on Modal H100 GPU"
    }
    
    SERVICE_INFO = {
        "service": "Crop Disease AI",
        "version": "3.0.0",
        "status": "running",
        "model": "UlizaLlama3-8B",
        "endpoints": {
            "health": "/health",
            "predict": "/predict"
        }
    }

# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def validate_image_file(content_type: str, file_size: int) -> bool:
    """Validate uploaded image file"""
    if not content_type or not content_type.startswith("image/"):
        return False
    
    if file_size > APIConstants.MAX_FILE_SIZE:
        return False
    
    return content_type in APIConstants.SUPPORTED_IMAGE_TYPES

def validate_language(language: str) -> bool:
    """Validate language parameter"""
    return language in APIConstants.SUPPORTED_LANGUAGES

# ==========================================
# OPENAPI TAGS
# ==========================================

OPENAPI_TAGS = [
    {
        "name": "Disease Prediction",
        "description": "Plant disease detection and treatment recommendations"
    },
    {
        "name": "Service Health",
        "description": "Service status and health monitoring endpoints"
    },
    {
        "name": "Service Info",
        "description": "Service information and metadata"
    }
]

# ==========================================
# CURL EXAMPLES
# ==========================================

class CurlExamples:
    """cURL command examples for testing the API"""
    
    BASE_URL = "https://snyoru--crop-disease-ai-fastapi-app.modal.run"
    
    HEALTH_CHECK = f'''
    curl -X GET "{BASE_URL}/health"
    '''
    
    SERVICE_INFO = f'''
    curl -X GET "{BASE_URL}/"
    '''
    
    PREDICT_ENGLISH = f'''
    curl -X POST "{BASE_URL}/predict" \\
      -F "file=@/path/to/plant-image.jpg" \\
      -F "language=en"
    '''
    
    PREDICT_SWAHILI = f'''
    curl -X POST "{BASE_URL}/predict" \\
      -F "file=@/path/to/plant-image.jpg" \\
      -F "language=sw"
    '''

if __name__ == "__main__":
    # Example of how to use the schemas
    import json
    
    # Create example responses
    english_response = PredictSuccessResponse(**ExampleResponses.PREDICT_SUCCESS_ENGLISH)
    swahili_response = PredictSuccessResponse(**ExampleResponses.PREDICT_SUCCESS_SWAHILI)
    health_response = HealthResponse(**ExampleResponses.HEALTH_CHECK)
    
    print("✅ Schema validation successful!")
    print(f"English Response: {english_response.json()}")
    print(f"Swahili Response: {swahili_response.json()}")
    print(f"Health Response: {health_response.json()}")
