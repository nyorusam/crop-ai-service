# ❓ Frequently Asked Questions

## General Questions

### What is the Crop Disease AI Service?

The Crop Disease AI Service is an AI-powered API that can identify plant diseases from leaf images and provide treatment recommendations in both English and Swahili. It uses advanced machine learning models including UlizaLlama3 for multilingual advice generation.

### What plant diseases can it detect?

The service can detect 39+ common plant diseases including:
- **Bacterial diseases**: Bacterial spot, bacterial blight
- **Fungal diseases**: Early blight, late blight, black rot, powdery mildew
- **Viral infections**: Various plant viruses
- **Nutrient deficiencies**: Nitrogen, potassium, magnesium deficiencies
- **Healthy plants**: Can also identify healthy plants

### How accurate is the disease detection?

The accuracy varies by disease type and image quality:
- **High confidence** (>80%): Very reliable predictions
- **Medium confidence** (60-80%): Good predictions, worth acting on
- **Low confidence** (<60%): Classified as "healthy" for safety

Overall accuracy is approximately 85-90% on clear, well-lit images.

---

## Technical Questions

### What image formats are supported?

**Supported formats**: JPEG, PNG, WebP
**Maximum file size**: 10MB
**Recommended resolution**: At least 224x224 pixels, ideally 800x800 or higher

### What languages are supported?

- **English** (`en`): Full technical terminology and detailed advice
- **Swahili** (`sw`): Culturally appropriate agricultural advice for East African context

### Is there an API rate limit?

The service uses auto-scaling, so there's no hard rate limit. However:
- **Cold starts**: First request may take 30+ seconds
- **Warm requests**: Subsequent requests typically take 2-5 seconds
- **Concurrent requests**: The system can handle multiple simultaneous requests

### Do you store uploaded images?

**No**. Images are:
- Processed in-memory only
- Never saved to disk
- Automatically discarded after processing
- Not logged or stored anywhere

---

## Usage Questions

### How do I get the best results?

Follow these image quality guidelines:
1. **Good lighting**: Natural daylight is best
2. **Clear focus**: Ensure the disease symptoms are sharp and visible
3. **Single subject**: Focus on one leaf or plant part
4. **Fill the frame**: Disease symptoms should be clearly visible
5. **Minimal background**: Reduce distracting background elements

### What if my plant disease isn't detected correctly?

1. **Check image quality**: Follow the guidelines above
2. **Try different angles**: Capture the most affected areas
3. **Verify lighting**: Avoid harsh shadows or overexposure
4. **Consider timing**: Some diseases are more visible at certain times
5. **Consult experts**: For rare diseases, consult local agricultural extension services

### Can I use this for commercial agriculture?

Yes, the API is suitable for:
- **Farm management systems**
- **Agricultural mobile apps**
- **Extension service tools**
- **Research platforms**
- **Educational applications**

### How do I integrate this into my mobile app?

See the [examples documentation](examples.md) for complete mobile integration examples including:
- React Native implementation
- Image capture best practices
- Error handling patterns
- Offline capability considerations

---

## Billing & Pricing

### Is the service free to use?

The current deployment appears to be running as a demonstration/development service. For production use, you should:
1. Contact the service maintainers for pricing information
2. Consider hosting your own instance using the provided code
3. Review the Modal Labs pricing for the underlying infrastructure

### What are the usage costs?

Costs depend on:
- **Number of requests**: Per-prediction pricing
- **GPU usage**: H100 GPU time for model inference
- **Storage**: Model caching and temporary storage
- **Bandwidth**: Image upload and response transfer

---

## Integration Questions

### Can I use this with my existing farm management system?

Yes! The service provides a standard REST API that can integrate with any system capable of making HTTP requests. See [API Reference](api-reference.md) for complete integration details.

### Do you provide SDKs for different programming languages?

Currently, there are example implementations for:
- **Python**: Full-featured client with retry logic
- **JavaScript/Node.js**: Server-side integration
- **JavaScript/Browser**: Client-side web integration
- **React Native**: Mobile app integration

### Can I host this service myself?

Yes! The complete source code is available, and you can deploy it using:
- **Modal Labs**: Using the provided `modal_app.py`
- **Other cloud providers**: Adapt the code for AWS, GCP, Azure
- **On-premises**: Deploy using Docker or Kubernetes

---

## Performance Questions

### Why is the first request slow?

The first request experiences a "cold start" where:
1. **Container initialization**: Setting up the runtime environment
2. **Model loading**: Loading AI models into GPU memory (UlizaLlama3 is 8GB)
3. **Dependency loading**: Importing required libraries

This typically takes 30-60 seconds but only happens after periods of inactivity.

### How can I improve response times?

1. **Keep service warm**: Send periodic health check requests
2. **Batch processing**: Group multiple predictions together
3. **Image optimization**: Resize images to optimal size (800x800)
4. **Async processing**: Use asynchronous clients for better throughput

### Can I process multiple images simultaneously?

Yes, the service can handle concurrent requests. However:
- **Memory limits**: GPU memory is shared across requests
- **Processing queue**: Requests are processed in order
- **Optimal batch size**: 3-5 concurrent requests work well

---

## Troubleshooting

### I'm getting "File must be an image" errors

**Common causes**:
- File extension not recognized (use .jpg, .png, .webp)
- Corrupted image file
- File uploaded as text instead of binary

**Solutions**:
```bash
# Verify file type
file your-image.jpg

# Convert if needed
convert image.bmp image.jpg

# Test with cURL
curl -X POST "API_URL/predict" -F "file=@image.jpg" -F "language=en"
```

### The advice is in the wrong language

**Check your request**:
```python
# Correct
data = {'language': 'sw'}  # Use 'en' or 'sw'

# Incorrect
data = {'language': 'swahili'}  # Don't use full language names
```

### I'm getting timeout errors

**Solutions**:
1. **Increase timeout**: Set timeout to 300+ seconds
2. **Reduce image size**: Use images under 2MB
3. **Implement retry logic**: Handle temporary failures
4. **Check internet connection**: Ensure stable connectivity

---

## Security Questions

### Is the API secure?

**Current security measures**:
- HTTPS encryption for all communications
- Input validation on file uploads and parameters
- No permanent storage of user data
- CORS headers properly configured

**For production use, consider adding**:
- API key authentication
- Rate limiting per user/IP
- Request logging and monitoring
- Input sanitization and validation

### Can I use this for sensitive agricultural data?

**Considerations**:
- Images are processed in-memory only
- No data is permanently stored
- Service runs on trusted infrastructure (Modal Labs)
- Consider data residency requirements for your region

---

## Model Questions

### Which AI models does the service use?

1. **Disease Classification**: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`
   - MobileNetV2 architecture optimized for plant disease detection
   - Trained on diverse plant disease datasets

2. **Language Generation**: `Jacaranda/UlizaLlama3`
   - 8-billion parameter language model
   - Specialized for English-Swahili translation
   - Culturally appropriate for East African agriculture

### How often are the models updated?

**Current models**:
- Disease classifier: Stable, well-tested version
- UlizaLlama3: Latest 2024 release

**Update policy**:
- Models are updated when significant improvements are available
- Backward compatibility is maintained
- Users are notified of major model changes

### Can I use custom models?

The current service uses fixed models, but you can:
1. **Fork the code**: Modify `modal_app.py` to use your models
2. **Train custom classifiers**: Use the same architecture with your data
3. **Fine-tune existing models**: Adapt models for specific crops or regions

---

## Development Questions

### How do I set up a development environment?

1. **Clone the repository**
2. **Install dependencies**: `pip install -r requirements.txt`
3. **Set up Modal account**: Follow Modal Labs setup guide
4. **Configure secrets**: Add Hugging Face token for model access
5. **Deploy locally**: `modal serve modal_app.py`

### Can I contribute to the project?

Contributions are welcome! Areas where help is needed:
- Additional plant disease datasets
- Support for more languages
- Performance optimizations
- Documentation improvements
- Mobile app examples

### How do I report bugs or request features?

1. **Check existing issues**: Review troubleshooting guide first
2. **Provide details**: Include error messages, request/response examples
3. **Include reproduction steps**: How to recreate the issue
4. **Specify environment**: OS, Python version, client library versions

---

## Pricing & Commercial Use

### Can I use this commercially?

**Model licensing**:
- Check the licenses for underlying models
- UlizaLlama3 may have specific licensing terms
- Disease classifier license should be reviewed

**Service usage**:
- Current demo deployment may have usage restrictions
- Consider hosting your own instance for commercial use
- Review Modal Labs terms for hosting requirements

### How do I get support for production use?

For production deployments:
1. **Review the source code**: Understand the full implementation
2. **Test thoroughly**: Validate accuracy for your specific use cases
3. **Monitor performance**: Set up proper logging and monitoring
4. **Plan scaling**: Consider traffic patterns and peak usage
5. **Security review**: Implement appropriate security measures

---

## Getting Started

### What's the quickest way to test the service?

```bash
# 1. Download a test image of a plant disease
# 2. Test with cURL
curl -X POST "https://snyoru--crop-disease-ai-fastapi-app.modal.run/predict" \
  -F "file=@plant-disease-image.jpg" \
  -F "language=en"

# 3. Check service health
curl -X GET "https://snyoru--crop-disease-ai-fastapi-app.modal.run/health"
```

### Where can I find more examples?

- **[Examples Documentation](examples.md)**: Comprehensive integration examples
- **[API Reference](api-reference.md)**: Complete API documentation  
- **[Troubleshooting Guide](troubleshooting.md)**: Common issues and solutions
- **Test files**: Use images in `test-assets/` folder for testing

### How do I stay updated on service changes?

- **Monitor this documentation**: Check for updates regularly
- **Test your integration**: Verify compatibility with new versions
- **Subscribe to notifications**: If available from the service maintainers

---

**Still have questions?** Check the other documentation files or test the service directly with the provided examples.
