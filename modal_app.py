import modal
import json
import os

# Create Modal app
app = modal.App("crop-disease-ai")

# Use the working CUDA image
image = (
    modal.Image.from_registry("nvidia/cuda:12.3.2-cudnn9-runtime-ubuntu22.04", add_python="3.11")
    .apt_install(
        "wget",
        "git", 
        "curl",
        "build-essential",
        "pkg-config"
    )
    .pip_install([
        "torch",
        "torchvision", 
        "transformers>=4.35.0",
        "sentencepiece",
        "protobuf",
        "pillow",
        "fastapi",
        "python-multipart",
        "numpy",
        "accelerate",
        "safetensors", 
        "requests",
        "huggingface_hub>=0.19.0",
        "bitsandbytes"
    ])
)

# Load disease treatments data with error handling
def load_disease_treatments():
    """Load disease treatments with proper error handling"""
    try:
        if os.path.exists("disease_treatments.json"):
            with open("disease_treatments.json", "r", encoding="utf-8") as f:
                data = json.load(f)
                print(f"✅ Loaded {len(data)} disease treatments from JSON file")
                return data
        else:
            print("⚠️ disease_treatments.json not found, using fallback data")
            return get_fallback_treatments()
    except Exception as e:
        print(f"❌ Error loading disease_treatments.json: {e}")
        return get_fallback_treatments()

def get_fallback_treatments():
    """Fallback disease treatments if JSON file is not available"""
    return {
        "healthy": {
            "treatment": "Continue good care practices. Your plant looks healthy!",
            "description": "Plant appears to be in good health with no visible diseases",
            "prevention": "Maintain proper watering, nutrition, and monitor regularly"
        },
        "Apple___Apple_scab": {
            "treatment": "Apply fungicide containing captan or myclobutanil. Remove infected leaves and improve air circulation.",
            "description": "Apple scab is a fungal disease that causes dark, scabby lesions on leaves and fruit",
            "prevention": "Plant resistant varieties, ensure good air circulation, avoid overhead watering"
        },
        "Pepper,_bell___Bacterial_spot": {
            "treatment": "Apply copper-based bactericide, remove infected plants",
            "description": "Bacterial disease causing dark spots on leaves and fruit",
            "prevention": "Use pathogen-free seeds, avoid overhead watering, crop rotation"
        },
        "Tomato___Bacterial_spot": {
            "treatment": "Apply copper-based bactericide, remove infected plants",
            "description": "Bacterial disease causing dark spots on leaves and fruit",
            "prevention": "Use pathogen-free seeds, practice crop rotation"
        },
        "Tomato___Early_blight": {
            "treatment": "Apply fungicide containing chlorothalonil, remove infected foliage",
            "description": "Fungal disease causing brown spots with concentric rings",
            "prevention": "Ensure good air circulation, avoid overhead watering"
        },
        "Potato___Late_blight": {
            "treatment": "Apply fungicide immediately, destroy infected plants",
            "description": "Serious fungal disease that can destroy entire crops quickly",
            "prevention": "Use resistant varieties, ensure good air circulation, monitor weather conditions"
        }
    }

# Load the treatments data
DISEASE_TREATMENTS = load_disease_treatments()

# Create Modal volume for persistent model storage
model_volume = modal.Volume.from_name("crop-models-cache", create_if_missing=True)

@app.cls(
    image=image,
    gpu="H100",
    memory=98304,  # 96GB RAM for UlizaLlama3 (increased from 64GB)
    timeout=7200,  # 2 hours for large model loading
    # Persist the models directory across runs to avoid repeated downloads
    volumes={"/models": model_volume},
    secrets=[modal.Secret.from_name("huggingface-secret")],
    scaledown_window=600,  # Keep container alive longer (10 minutes)
)
class CropDiseaseAI:
    """CropDiseaseAI with synchronous classifier load and background mBART load.

    Contract:
    - Inputs: image bytes, language ('en'|'sw')
    - Outputs: JSON with disease, confidence, treatment, description, prevention, advice
    - Error modes: returns template advice if LLM not ready or fails
    """

    def __init__(self):
        # Track LLM readiness and background future
        self._llm_future = None
        self._llm_lock = None

    @modal.enter()
    def initialize(self):
        """Runs once when the container starts: load classifier and UlizaLlama3 with proper authentication."""
        # Import heavy libs inside the method to avoid import-time overhead
        import threading
        import torch
        import os
        from transformers import AutoImageProcessor, AutoModelForImageClassification, AutoTokenizer, AutoModelForCausalLM
        from huggingface_hub import login

        print("🚀 Container initializing with H100 GPU and 96GB RAM...")
        print(f"🔥 CUDA available: {torch.cuda.is_available()}")
        if torch.cuda.is_available():
            print(f"🔥 GPU: {torch.cuda.get_device_name()}")
            print(f"🔥 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.1f} GB")

        # Step 1: Authenticate with Hugging Face
        try:
            hf_token = os.environ.get("HUGGINGFACE_TOKEN")
            if hf_token:
                login(token=hf_token, add_to_git_credential=True)
                print("✅ Hugging Face authentication successful")
            else:
                print("⚠️ No HF token found - may fail for gated models")
        except Exception as e:
            print(f"⚠️ HF auth warning: {e}")

        # Ensure the disease DB is available
        self.disease_treatments = DISEASE_TREATMENTS

        # Create lock for LLM usage
        self._llm_lock = threading.Lock()
        self._llm_loaded = False

        # Step 2: Load classifier (lightweight model first)
        print("\n📋 LOADING CLASSIFIER...")
        try:
            classifier_cache_dir = "/models/classifier"
            os.makedirs(classifier_cache_dir, exist_ok=True)
            
            model_name = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
            
            # Check if cached
            if os.path.exists(f"{classifier_cache_dir}/config.json"):
                print("📂 Loading classifier from cache...")
                self.image_processor = AutoImageProcessor.from_pretrained(classifier_cache_dir)
                self.classifier_model = AutoModelForImageClassification.from_pretrained(classifier_cache_dir)
            else:
                print("📥 Downloading classifier...")
                self.image_processor = AutoImageProcessor.from_pretrained(model_name)
                self.classifier_model = AutoModelForImageClassification.from_pretrained(model_name)
                # Cache it
                self.image_processor.save_pretrained(classifier_cache_dir)
                self.classifier_model.save_pretrained(classifier_cache_dir)
                print("💾 Classifier cached for future use")

            if torch.cuda.is_available():
                self.classifier_model = self.classifier_model.cuda()
                print("✅ Classifier loaded on GPU")
            else:
                print("✅ Classifier loaded on CPU")

        except Exception as e:
            print(f"❌ Failed to load classifier: {e}")
            raise

        # Step 3: Load UlizaLlama3 (heavy model)
        print("\n🦙 LOADING ULIZALLAMA3...")
        try:
            uliza_cache_dir = "/models/uliza_llama3"
            os.makedirs(uliza_cache_dir, exist_ok=True)
            uliza_model_name = "Jacaranda/UlizaLlama3"
            
            # Check if model is already cached
            if os.path.exists(f"{uliza_cache_dir}/config.json"):
                print("🚀 Found cached UlizaLlama3 - loading from persistent storage...")
                
                # Load from cache
                self.uliza_tokenizer = AutoTokenizer.from_pretrained(uliza_cache_dir)
                self.uliza_model = AutoModelForCausalLM.from_pretrained(
                    uliza_cache_dir,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else None,
                    low_cpu_mem_usage=True
                )
                print("✅ UlizaLlama3 loaded from cache successfully")
            else:
                print("📥 First time loading - downloading and caching UlizaLlama3...")
                print("⏳ This will take several minutes but only happens once...")
                
                import time
                start_time = time.time()
                
                # Download with authentication
                self.uliza_tokenizer = AutoTokenizer.from_pretrained(
                    uliza_model_name,
                    trust_remote_code=True,
                    use_auth_token=True
                )
                
                print("📥 Tokenizer downloaded, now loading model...")
                self.uliza_model = AutoModelForCausalLM.from_pretrained(
                    uliza_model_name,
                    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                    device_map="auto" if torch.cuda.is_available() else None,
                    low_cpu_mem_usage=True,
                    trust_remote_code=True,
                    use_auth_token=True
                )
                
                download_time = time.time() - start_time
                print(f"✅ UlizaLlama3 downloaded in {download_time:.1f} seconds")
                
                # Cache the model for future use
                print("💾 Caching UlizaLlama3 to persistent storage...")
                self.uliza_tokenizer.save_pretrained(uliza_cache_dir)
                self.uliza_model.save_pretrained(uliza_cache_dir)
                
                # Commit to Modal volume
                model_volume.commit()
                print("💾 Model cached to Modal volume successfully")
            
            # Ensure pad token is set
            if self.uliza_tokenizer.pad_token is None:
                self.uliza_tokenizer.pad_token = self.uliza_tokenizer.eos_token
            
            # Step 4: Test the model
            print("🧪 Running UlizaLlama3 smoke test...")
            try:
                test_prompt = "Translate to Swahili: Hello world"
                test_tokens = self.uliza_tokenizer.encode(test_prompt, return_tensors="pt")
                if torch.cuda.is_available():
                    test_tokens = test_tokens.cuda()
                
                with torch.no_grad():
                    output = self.uliza_model.generate(
                        test_tokens,
                        max_new_tokens=10,
                        do_sample=False,
                        pad_token_id=self.uliza_tokenizer.pad_token_id
                    )
                
                test_response = self.uliza_tokenizer.decode(output[0][len(test_tokens[0]):], skip_special_tokens=True)
                print(f"✅ UlizaLlama3 test successful: '{test_response.strip()}'")
            except Exception as e:
                print(f"⚠️ UlizaLlama3 smoke test failed: {e}")
            
            self._llm_loaded = True
            print("🎉 UlizaLlama3 fully loaded and ready for use!")
            
        except Exception as e:
            print(f"❌ UlizaLlama3 loading failed: {e}")
            print("🔄 Falling back to template-only mode")
            self.uliza_model = None
            self.uliza_tokenizer = None
            self._llm_loaded = False
            
        # Final status report
        if torch.cuda.is_available():
            gpu_memory_used = torch.cuda.memory_allocated() / 1e9
            gpu_memory_total = torch.cuda.get_device_properties(0).total_memory / 1e9
            print(f"\n📊 GPU Memory Usage: {gpu_memory_used:.1f}GB / {gpu_memory_total:.1f}GB")
        
        print(f"\n🎯 INITIALIZATION COMPLETE:")
        print(f"   📋 Classifier: ✅ Ready")
        print(f"   🦙 UlizaLlama3: {'✅ Ready' if self._llm_loaded else '❌ Using templates'}")
        print("Container ready to serve requests!")

        # Ensure the disease DB is available
        self.disease_treatments = DISEASE_TREATMENTS

        # Create lock for LLM usage
        self._llm_lock = threading.Lock()
        self._llm_loaded = False

        # Load classifier eagerly so predictions are responsive
        try:
            model_name = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
            print("🔍 Loading plant disease classifier...")
            self.image_processor = AutoImageProcessor.from_pretrained(model_name, cache_dir="/models/hf_cache")
            self.classifier_model = AutoModelForImageClassification.from_pretrained(model_name, cache_dir="/models/hf_cache")

            if torch.cuda.is_available():
                self.classifier_model = self.classifier_model.cuda()
                print("✅ Classifier loaded on GPU")
            else:
                print("✅ Classifier loaded on CPU")

        except Exception as e:
            print(f"❌ Failed to load classifier at container start: {e}")
            raise

        # Load UlizaLlama3 for Swahili translation
        try:
            print("🌐 Loading UlizaLlama3 for Swahili translation...")
            print("⏳ This may take several minutes on first load...")
            uliza_model_name = "Jacaranda/UlizaLlama3"
            
            # Check if model is already cached
            import os
            model_cache_path = "/models/hf_cache/models--Jacaranda--UlizaLlama3"
            if os.path.exists(model_cache_path):
                print("� Found cached UlizaLlama3 model - loading from persistent storage...")
            else:
                print("📥 First time loading - will download and cache UlizaLlama3...")
            
            print("�📥 Step 1/3: Loading tokenizer...")
            self.uliza_tokenizer = AutoTokenizer.from_pretrained(
                uliza_model_name,
                cache_dir="/models/hf_cache",
                trust_remote_code=True
            )
            
            # Ensure pad token is set
            if self.uliza_tokenizer.pad_token is None:
                self.uliza_tokenizer.pad_token = self.uliza_tokenizer.eos_token
            print("✅ Tokenizer loaded successfully")
            
            print("📥 Step 2/3: Loading UlizaLlama3 model (this is the slow part)...")
            import time
            start_time = time.time()
            
            self.uliza_model = AutoModelForCausalLM.from_pretrained(
                uliza_model_name,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None,
                cache_dir="/models/hf_cache",
                low_cpu_mem_usage=True,
                trust_remote_code=True
            )
            
            load_time = time.time() - start_time
            print(f"✅ Model loaded in {load_time:.1f} seconds")
            
            # Commit the volume to ensure caching
            model_volume.commit()
            print("💾 Model cached to persistent volume")
            
            print("📥 Step 3/3: Running smoke test...")
            # Quick smoke test
            try:
                test_prompt = "Translate to Swahili: Hello"
                test_tokens = self.uliza_tokenizer.encode(test_prompt, return_tensors="pt")
                if torch.cuda.is_available():
                    test_tokens = test_tokens.cuda()
                
                with torch.no_grad():
                    output = self.uliza_model.generate(
                        test_tokens,
                        max_new_tokens=10,
                        do_sample=False,
                        pad_token_id=self.uliza_tokenizer.pad_token_id
                    )
                print("✅ UlizaLlama3 smoke test successful")
            except Exception as e:
                print(f"⚠️ UlizaLlama3 smoke test failed: {e}")
            
            self._llm_loaded = True
            print("🎉 UlizaLlama3 fully loaded and ready for use!")
            
        except Exception as e:
            print(f"❌ UlizaLlama3 loading failed: {e}")
            print("🔄 Falling back to template-only mode")
            self.uliza_model = None
            self.uliza_tokenizer = None
            self._llm_loaded = False
            
        print("Container initialization completed!")

    def _llm_ready(self) -> bool:
        """Return True if UlizaLlama3 is loaded and ready for use."""
        is_loaded = getattr(self, '_llm_loaded', False)
        has_model = hasattr(self, 'uliza_model') and self.uliza_model is not None
        
        if is_loaded and has_model:
            return True
        
        # If not ready, log status for debugging
        if not is_loaded:
            print("🔄 UlizaLlama3 not yet marked as loaded")
        elif not has_model:
            print("🔄 UlizaLlama3 model object not available")
            
        return False

    def _predict_disease(self, image) -> tuple[str, float]:
        """Predict disease from plant leaf image (classifier must be preloaded by initialize)."""
        import torch

        inputs = self.image_processor(image, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}

        with torch.no_grad():
            outputs = self.classifier_model(**inputs)
            predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)

            confidence = float(predictions.max().cpu())
            predicted_class_idx = predictions.argmax().item()
            disease_name = self.classifier_model.config.id2label[predicted_class_idx]

            if confidence < 0.6:
                return "healthy", confidence

            return disease_name, confidence

    def _generate_uliza_advice(self, disease: str, treatment: str, lang: str) -> str:
        """Generate advice using UlizaLlama3 if available; otherwise return enhanced template advice."""
        import torch

        # If LLM not ready, use the enhanced templates immediately (non-blocking)
        if not self._llm_ready():
            print("⚠️ UlizaLlama3 not ready yet — returning enhanced template advice")
            return self._get_enhanced_template_advice(disease, treatment, lang)

        # Generate advice directly in the target language using UlizaLlama3
        try:
            disease_display = disease.replace("___", " ").replace("_", " ").title()
            
            # Create a structured prompt that matches the UI format
            if lang == "en":
                prompt = f"""You are an expert agricultural advisor. A farmer's plant has been diagnosed with {disease_display}. Provide structured advice in this exact format:

CARE SCHEDULE:
- Immediate: [specific immediate action]
- Day 3-7: [treatment application and spacing improvements]
- Week 2-3: [monitoring for new infections]

TREATMENT RECOMMENDATIONS:
• [specific treatment step 1]
• [specific treatment step 2]
• [specific treatment step 3]
• [specific treatment step 4]

PREVENTION & CARE TIPS:
• [prevention tip 1]
• [prevention tip 2]
• [prevention tip 3]

Disease: {disease_display}
Treatment: {treatment}

Response:"""
            else:  # Swahili (sw)
                prompt = f"""Wewe ni mshauri wa kilimo. Mmea wa mkulima amegunduliwa ana ugonjwa wa {disease_display}. Toa ushauri kwa muundo huu:

RATIBA YA UANGALIZI:
- Mara moja: [hatua ya haraka]
- Siku 3-7: [kutumia dawa na kuboresha nafasi]
- Wiki 2-3: [kufuatilia maambukizi mapya]

MAPENDEKEZO YA MATIBABU:
• [hatua ya matibabu 1]
• [hatua ya matibabu 2]
• [hatua ya matibabu 3]
• [hatua ya matibabu 4]

VIDOKEZO VYA KUZUIA NA UANGALIZI:
• [kidokezo cha kuzuia 1]
• [kidokezo cha kuzuia 2]
• [kidokezo cha kuzuia 3]

Ugonjwa: {disease_display}
Matibabu: {treatment}

Jibu:"""

            with self._llm_lock:
                inputs = self.uliza_tokenizer.encode(prompt, return_tensors="pt", max_length=512, truncation=True)
                
                if torch.cuda.is_available():
                    inputs = inputs.cuda()

                target_lang = "English" if lang == "en" else "Swahili"
                print(f"🤖 UlizaLlama3: generating {target_lang} agricultural advice...")
                
                with torch.no_grad():
                    outputs = self.uliza_model.generate(
                        inputs,
                        max_new_tokens=400,
                        do_sample=True,
                        temperature=0.7,
                        top_p=0.9,
                        repetition_penalty=1.1,
                        pad_token_id=self.uliza_tokenizer.pad_token_id,
                        eos_token_id=self.uliza_tokenizer.eos_token_id
                    )

                # Decode only the new tokens (response)
                response = self.uliza_tokenizer.decode(outputs[0][len(inputs[0]):], skip_special_tokens=True)
                
                # Clean up the response
                advice_text = response.strip()
                
                # Remove any prompt artifacts that might leak through
                cleanup_patterns = [
                    'You are an expert', 'Wewe ni mshauri',
                    'Plant Disease:', 'Ugonjwa wa Mmea:',
                    'Treatment Information:', 'Maelezo ya Matibabu:',
                    'Please provide', 'Tafadhali toa',
                    'Advice:', 'Ushauri:'
                ]
                
                for pattern in cleanup_patterns:
                    if advice_text.startswith(pattern):
                        # Find the end of this line and start from the next
                        next_line = advice_text.find('\n')
                        if next_line > 0:
                            advice_text = advice_text[next_line+1:].strip()
                
                # Quality check - ensure we have substantial content
                if len(advice_text) > 50 and advice_text.count('.') >= 2:
                    print(f"✅ UlizaLlama3 generated {target_lang} advice: {len(advice_text)} characters")
                    return advice_text
                else:
                    print(f"⚠️ UlizaLlama3 {target_lang} output quality check failed — falling back to template")
                    return self._get_enhanced_template_advice(disease, treatment, lang)

        except Exception as e:
            print(f"❌ UlizaLlama3 runtime error: {e}")
            return self._get_enhanced_template_advice(disease, treatment, lang)

    def _get_enhanced_template_advice(self, disease: str, treatment: str, lang: str) -> str:
        """Enhanced template-based advice with structured UI format"""
        disease_display = disease.replace("___", " ").replace("_", " ").title()
        
        if lang == "sw":
            if disease == "healthy":
                return """RATIBA YA UANGALIZI:
- Mara moja: Hakikisha mmea una maji yakutosha
- Siku 3-7: Tumia mbolea za kikaboni na kagua majani
- Wiki 2-3: Fuatilia ukuaji na dalili za ugonjwa

MAPENDEKEZO YA UANGALIZI:
• Mwagilia kwa makini bila kuongeza maji
• Tumia mbolea za kikaboni kila wiki 4
• Kagua majani kila siku kwa dalili za ugonjwa
• Hakikisha mwanga wa kutosha (masaa 6+)

VIDOKEZO VYA KUDUMISHA AFYA:
• Safisha mazingira ya mmea mara kwa mara
• Ondoa magugu na mabaki ya majani
• Tumia udongo wenye rutuba"""
            
            if "bacterial" in disease.lower():
                return f"""RATIBA YA UANGALIZI:
- Mara moja: Ondoa majani yaliyoathiriwa mara moja
- Siku 3-7: Tumia dawa ya chuma na boresha mzunguko wa hewa
- Wiki 2-3: Fuatilia maambukizi mapya na dalili za kupona

MAPENDEKEZO YA MATIBABU:
• Ondoa majani yaliyoathiriwa haraka
• Tumia dawa ya chuma dhidi ya bakteria (copper bactericide)
• Boresha mzunguko wa hewa kwa kukata matawi
• Mwagilia ardhini, si juu ya majani

VIDOKEZO VYA KUZUIA NA UANGALIZI:
• Safisha vifaa vyako kwa pombe (alcohol) baada ya kutumia
• Epuka kumwagilia majani moja kwa moja
• Panga mimea kwa nafasi za kutosha"""
            
            elif any(term in disease.lower() for term in ["fungal", "blight", "spot", "rust"]):
                return f"""RATIBA YA UANGALIZI:
- Mara moja: Ondoa sehemu zilizo na ugonjwa haraka
- Siku 3-7: Tumia dawa ya kuvu na boresha udongo
- Wiki 2-3: Fuatilia mabadiliko na ongeza ulinzi

MAPENDEKEZO YA MATIBABU:
• Tumia dawa ya kuvu (fungicide) kila juma 1-2
• Ondoa sehemu zilizo na ugonjwa wakati wa jua
• Hakikisha maji hayamwagiki juu ya majani
• Panga mimea kwa nafasi za kutosha

VIDOKEZO VYA KUZUIA NA UANGALIZI:
• Ongeza udongo wenye rutuba
• Epuka mazingira ya unyevu sana
• Tumia aina za mimea zinazostahimili ugonjwa"""
            
            else:
                return f"""RATIBA YA UANGALIZI:
- Mara moja: Fuatilia mmea kwa makini
- Siku 3-7: Tumia matibabu yanayopendekezwa
- Wiki 2-3: Kagua mabadiliko na uimarishaji

MAPENDEKEZO YA MATIBABU:
• Fuatilia mmea kila siku
• Hakikisha mazingira mazuri (maji, mwanga, hewa)
• Tumia mbinu za kizazi cha asili
• Wasiliana na mtaalamu wa kilimo ikiwa tatizo linazidi

VIDOKEZO VYA UANGALIZI:
• Andika maelezo ya mabadiliko unayoona
• Tumia mazao ya mtandao wa mazingira
• Jifunze kuhusu aina za mimea"""
        
        else:  # English
            if disease == "healthy":
                return """CARE SCHEDULE:
- Immediate: Ensure plant has adequate water and nutrition
- Day 3-7: Apply organic fertilizer and inspect leaves
- Week 2-3: Monitor growth and watch for disease signs

TREATMENT RECOMMENDATIONS:
• Provide consistent watering without overwatering
• Apply organic fertilizer every 4 weeks
• Inspect leaves daily for early disease detection
• Ensure adequate sunlight (6+ hours daily)

PREVENTION & CARE TIPS:
• Maintain clean growing environment regularly
• Remove weeds and dead plant material
• Use nutrient-rich, well-draining soil"""
            
            if "bacterial" in disease.lower():
                return f"""CARE SCHEDULE:
- Immediate: Remove all infected leaves immediately
- Day 3-7: Apply treatment and improve spacing
- Week 2-3: Monitor for new infections

TREATMENT RECOMMENDATIONS:
• Remove affected leaves immediately and dispose away from garden
• Apply copper-based bactericide spray
• Improve air circulation by pruning and proper plant spacing
• Water at soil level only, never on leaves

PREVENTION & CARE TIPS:
• Disinfect tools with 70% alcohol between uses
• Avoid overhead watering which can spread diseases
• Space plants properly for better airflow"""
            
            elif any(term in disease.lower() for term in ["fungal", "blight", "spot", "rust"]):
                return f"""CARE SCHEDULE:
- Immediate: Remove infected plant material immediately
- Day 3-7: Apply fungicide treatment and improve spacing
- Week 2-3: Monitor for new infections

TREATMENT RECOMMENDATIONS:
• Apply fungicide spray every 7-14 days according to instructions
• Remove infected plant material during dry weather
• Ensure proper drainage and avoid overhead watering
• Increase plant spacing for better airflow

PREVENTION & CARE TIPS:
• Add organic matter to improve soil health
• Avoid humid conditions around plants
• Choose disease-resistant plant varieties when available"""
            
            else:
                return f"""CARE SCHEDULE:
- Immediate: Monitor plant condition daily
- Day 3-7: Apply treatment and improve spacing
- Week 2-3: Monitor for new infections

TREATMENT RECOMMENDATIONS:
• Monitor plant condition daily
• Optimize growing conditions (water, light, air circulation)
• Use organic treatment methods when possible
• Consult local agricultural extension if condition worsens

PREVENTION & CARE TIPS:
• Document changes and treatment effectiveness
• Use integrated pest management approaches
• Learn about disease-resistant varieties"""

    def _get_treatment_info(self, disease_name: str) -> dict:
        """Get treatment info with fuzzy matching for disease variations"""
        if disease_name in self.disease_treatments:
            return self.disease_treatments[disease_name]
        
        disease_lower = disease_name.lower()
        disease_mappings = {
            "bell pepper with bacterial spot": "Pepper,_bell___Bacterial_spot",
            "pepper bacterial spot": "Pepper,_bell___Bacterial_spot",
            "tomato bacterial spot": "Tomato___Bacterial_spot",
            "potato early blight": "Potato___Early_blight",
            "potato late blight": "Potato___Late_blight",
        }
        
        for key, mapped_name in disease_mappings.items():
            if key in disease_lower:
                return self.disease_treatments.get(mapped_name, {})
        
        if "bacterial" in disease_lower:
            return {
                "treatment": "Apply copper-based bactericide. Remove affected plant parts and improve air circulation.",
                "description": "Bacterial infection affecting the plant, causing dark lesions and spots.",
                "prevention": "Use pathogen-free seeds, avoid overhead watering, ensure good air circulation, practice crop rotation."
            }
        elif any(term in disease_lower for term in ["fungal", "blight", "spot", "mildew"]):
            return {
                "treatment": "Apply appropriate fungicide. Remove infected plant material and improve air circulation.",
                "description": "Fungal disease affecting plant health and productivity.",
                "prevention": "Ensure good drainage, avoid overhead irrigation, maintain proper plant spacing, practice crop rotation."
            }
        
        return {}

    @modal.method()
    def predict(self, image_bytes: bytes, language: str = "en") -> dict:
        """Main prediction method called from web API"""
        from io import BytesIO
        from PIL import Image
        
        try:
            print(f"🔍 Processing image prediction (language: {language})")
            
            image = Image.open(BytesIO(image_bytes)).convert("RGB")
            print(f"📸 Image processed: {image.size}")
            
            disease, confidence = self._predict_disease(image)
            print(f"🦠 Prediction: {disease} (confidence: {confidence:.3f})")
            
            treatment_info = self._get_treatment_info(disease)
            
            if treatment_info:
                treatment = treatment_info.get("treatment", "No specific treatment found. Consult agricultural extension services.")
                description = treatment_info.get("description", "")
                prevention = treatment_info.get("prevention", "")
            else:
                treatment = "Apply appropriate treatment based on disease type. Consult agricultural extension services for specific guidance."
                description = f"Disease detected: {disease.replace('_', ' ')}"
                prevention = "Maintain good plant hygiene and monitor regularly."
            
            # Generate advice using UlizaLlama3
            advice = self._generate_uliza_advice(disease, treatment, language)
            print(f"💡 Advice generated successfully")
            
            return {
                "disease": disease,
                "confidence": round(confidence, 3),
                "treatment": treatment,
                "description": description,
                "prevention": prevention,
                "advice": advice,
                "status": "success",
                "language": language
            }
            
        except Exception as e:
            print(f"❌ Error in prediction: {str(e)}")
            return {
                "error": str(e),
                "status": "error"
            }

# FastAPI web application
@app.function(
    image=image,
    memory=1024,
    timeout=300,
)
@modal.asgi_app()
def fastapi_app():
    from fastapi import FastAPI, UploadFile, File, HTTPException, Form
    from fastapi.middleware.cors import CORSMiddleware
    
    web_app = FastAPI(
        title="Crop Disease AI Service", 
        version="3.0.0",
        description="AI-powered crop disease detection with UlizaLlama3 multilingual support"
    )
    
    web_app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    @web_app.get("/")
    async def root():
        return {
            "service": "Crop Disease AI",
            "version": "3.0.0",
            "status": "running",
            "model": "UlizaLlama3-8B",
            "endpoints": {
                "health": "/health",
                "predict": "/predict"
            }
        }
    
    @web_app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "service": "Crop Disease AI",
            "version": "3.0.0",
            "gpu_enabled": True,
            "model": "UlizaLlama3-8B multilingual",
            "message": "Service is running on Modal A100 GPU"
        }
    
    @web_app.post("/predict")
    async def predict_crop_disease(
        file: UploadFile = File(..., description="Plant leaf image"),
        language: str = Form(default="en", description="Response language: 'en' or 'sw'")
    ):
        """
        Predict crop disease from uploaded image
        
        Parameters:
        - file: Upload an image of a plant leaf
        - language: Choose response language ('en' for English, 'sw' for Swahili)
        
        Returns:
        - Disease prediction with confidence score
        - Treatment recommendations
        - Expert farming advice in chosen language (powered by UlizaLlama3)
        """
        if language not in ["en", "sw"]:
            raise HTTPException(
                status_code=400, 
                detail="Language must be 'en' (English) or 'sw' (Swahili)"
            )
        
        if not file.content_type or not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=400, 
                detail="File must be an image (JPEG, PNG, etc.)"
            )
        
        try:
            image_data = await file.read()
            
            if len(image_data) == 0:
                raise HTTPException(status_code=400, detail="Empty image file")
            
            model = CropDiseaseAI()
            result = model.predict.remote(image_data, language)
            
            if result["status"] == "error":
                raise HTTPException(status_code=500, detail=result["error"])
            
            return result
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")
    
    return web_app

if __name__ == "__main__":
    pass