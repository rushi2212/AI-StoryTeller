# app_streamlit_story.py
import streamlit as st
from PIL import Image
import io, requests, os
import textwrap
from gtts import gTTS
from transformers import BlipProcessor, BlipForConditionalGeneration
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, Spacer
from pyngrok import ngrok
import tempfile
import google.generativeai as genai
import torch
import time
import base64

# Authentication - REPLACE WITH YOUR ACTUAL CREDENTIALS
NGROK_AUTH_TOKEN="your_ngrok_auth_token"
GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Streamlit Page Setup
st.set_page_config(
    page_title="MagicStory AI",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with modern UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .main-header {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        text-align: center;
    }
    
    .main-header h1 {
        color: white;
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        background: linear-gradient(45deg, #fff, #e0e7ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .main-header p {
        color: #e0e7ff;
        font-size: 1.2rem;
        font-weight: 300;
    }
    
    .card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: transform 0.3s ease;
    }
    
    .card:hover {
        transform: translateY(-5px);
    }
    
    .sidebar .sidebar-content {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    
    .stButton>button {
        background: linear-gradient(45deg, #667eea, #764ba2);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 15px;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(102, 126, 234, 0.3);
    }
    
    .upload-area {
        border: 2px dashed rgba(255, 255, 255, 0.3);
        border-radius: 20px;
        padding: 3rem;
        text-align: center;
        background: rgba(255, 255, 255, 0.05);
        transition: all 0.3s ease;
    }
    
    .upload-area:hover {
        border-color: rgba(255, 255, 255, 0.5);
        background: rgba(255, 255, 255, 0.1);
    }
    
    .story-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem 0;
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
    }
    
    .caption-badge {
        background: linear-gradient(45deg, #667eea, #764ba2);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 25px;
        margin: 0.5rem;
        display: inline-block;
        font-size: 0.9rem;
    }
    
    .feature-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
    }
    
    .progress-bar {
        height: 6px;
        background: rgba(255, 255, 255, 0.2);
        border-radius: 3px;
        overflow: hidden;
        margin: 1rem 0;
    }
    
    .progress-fill {
        height: 100%;
        background: linear-gradient(45deg, #667eea, #764ba2);
        border-radius: 3px;
        transition: width 0.3s ease;
    }
    
    .download-btn {
        background: linear-gradient(45deg, #00b09b, #96c93d);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 15px;
        font-weight: 600;
        margin: 0.5rem;
        transition: all 0.3s ease;
    }
    
    .download-btn:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(0, 176, 155, 0.3);
    }
    
    .image-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .image-card {
        background: white;
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease;
    }
    
    .image-card:hover {
        transform: scale(1.05);
    }
    
    .stats-card {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 1rem;
        text-align: center;
        margin: 0.5rem;
    }
    
    .stats-number {
        font-size: 2rem;
        font-weight: 700;
        color: white;
        margin: 0.5rem 0;
    }
    
    .stats-label {
        font-size: 0.9rem;
        color: #e0e7ff;
    }
</style>
""", unsafe_allow_html=True)

# Header Section
st.markdown("""
<div class="main-header">
    <h1>✨ MagicStory AI</h1>
    <p>Transform your images into captivating stories with AI magic</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h2 style="color: white; margin-bottom: 0.5rem;">🎛️ Controls</h2>
        <p style="color: #e0e7ff; font-size: 0.9rem;">Customize your storytelling experience</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("📖 Story Settings")
        tone = st.selectbox(
            "Story Tone",
            ["Adventurous 🏔️", "Whimsical 🎠", "Romantic 💕", "Mysterious 🕵️", 
             "Humorous 😄", "Calm 🌊", "Fantasy 🐉", "Sci-Fi 🚀", "Historical 🏛️"],
            help="Choose the mood for your story"
        )
        length_label = st.selectbox(
            "Story Length",
            ["Short (200-300 words) 📝", "Medium (300-600 words) 📖", "Long (600-1000 words) 📚"],
            help="Select how detailed you want your story to be"
        )
        language = st.selectbox(
            "Audio Language",
            ["en", "es", "fr", "de", "it", "ja", "ko"],
            format_func=lambda x: {
                "en": "English 🇺🇸", "es": "Spanish 🇪🇸", "fr": "French 🇫🇷", 
                "de": "German 🇩🇪", "it": "Italian 🇮🇹", "ja": "Japanese 🇯🇵", 
                "ko": "Korean 🇰🇷"
            }[x],
            help="Choose language for audio narration"
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🔧 Advanced")
        creativity = st.slider(
            "Creativity Level",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            help="Higher values make the story more creative and unpredictable"
        )
        include_images_in_pdf = st.checkbox("Include images in PDF", value=True)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.subheader("🌐 Deployment")
        start_ngrok = st.checkbox("Enable Public Sharing")
        if start_ngrok and NGROK_AUTH_TOKEN != "YOUR_NGROK_AUTH_TOKEN":
            try:
                ngrok.set_auth_token(NGROK_AUTH_TOKEN)
                url = ngrok.connect(8501)
                st.success(f"Public URL: {url}")
            except Exception as e:
                st.error(f"Ngrok error: {e}")
        elif start_ngrok:
            st.warning("Please set your Ngrok auth token")
        st.markdown('</div>', unsafe_allow_html=True)

# Main Content
col1, col2 = st.columns([2, 1])

with col1:
    # Upload Section
    st.markdown("""
    <div class="card">
        <h2>📸 Upload Your Images</h2>
        <p>Select multiple images to create a connected story</p>
    </div>
    """, unsafe_allow_html=True)
    
    uploaded_images = st.file_uploader(
        "Upload images here",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        help="Upload 1-10 images for best results"
    )
    
    if uploaded_images:
        st.markdown(f"""
        <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <h3>🎨 Your Images ({len(uploaded_images)} uploaded)</h3>
                <span style="background: rgba(102, 126, 234, 0.2); color: #667eea; padding: 0.5rem 1rem; border-radius: 15px; font-weight: 600;">
                    {len(uploaded_images)} images
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Image grid
        cols = st.columns(min(4, len(uploaded_images)))
        for idx, img in enumerate(uploaded_images):
            with cols[idx % len(cols)]:
                st.markdown('<div class="image-card">', unsafe_allow_html=True)
                st.image(img, use_container_width=True, caption=f"Image {idx+1}")
                st.markdown('</div>', unsafe_allow_html=True)

with col2:
    # Features & Stats
    st.markdown("""
    <div class="card">
        <h2>🚀 Features</h2>
        <div style="margin: 1rem 0;">
            <div style="display: flex; align-items: center; margin: 1rem 0;">
                <span style="font-size: 1.5rem; margin-right: 1rem;">🤖</span>
                <div>
                    <strong>AI-Powered</strong>
                    <p style="margin: 0; color: #e0e7ff; font-size: 0.9rem;">Advanced Gemini AI for creative storytelling</p>
                </div>
            </div>
            <div style="display: flex; align-items: center; margin: 1rem 0;">
                <span style="font-size: 1.5rem; margin-right: 1rem;">🎵</span>
                <div>
                    <strong>Audio Narration</strong>
                    <p style="margin: 0; color: #e0e7ff; font-size: 0.9rem;">Natural sounding voice synthesis</p>
                </div>
            </div>
            <div style="display: flex; align-items: center; margin: 1rem 0;">
                <span style="font-size: 1.5rem; margin-right: 1rem;">📄</span>
                <div>
                    <strong>PDF Export</strong>
                    <p style="margin: 0; color: #e0e7ff; font-size: 0.9rem;">Beautiful formatted documents</p>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats
    if uploaded_images:
        st.markdown("""
        <div class="card">
            <h2>📊 Quick Stats</h2>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-number">{len(uploaded_images)}</div>
                <div class="stats-label">Images</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            word_target = {"Short": "200-300", "Medium": "300-600", "Long": "600-1000"}
            target = word_target[length_label.split(" ")[0]]
            st.markdown(f"""
            <div class="stats-card">
                <div class="stats-number">{target}</div>
                <div class="stats-label">Words Target</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("</div></div>", unsafe_allow_html=True)

# Load models with caching
@st.cache_resource
def load_models():
    try:
        processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-large")
        model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-large")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        model = model.to(device)
        return processor, model
    except Exception as e:
        st.error(f"Model loading failed: {e}")
        return None, None

def initialize_gemini():
    try:
        if GEMINI_API_KEY != "YOUR_GEMINI_API_KEY":
            genai.configure(api_key=GEMINI_API_KEY)
            # Use gemini-1.5-flash-latest for better compatibility
            model = genai.GenerativeModel("gemini-2.5-flash")
            return model
        else:
            st.error("Please set your Gemini API key in the code")
            return None
    except Exception as e:
        st.error(f"Gemini setup failed: {e}")
        return None

# Initialize models
processor, blip_model = load_models()
gemini_model = initialize_gemini()

def get_captions(images):
    captions = []
    if processor is None or blip_model is None:
        return ["Model not available"] * len(images)
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for i, img in enumerate(images):
        try:
            status_text.text(f"🖼️ Analyzing image {i+1} of {len(images)}...")
            if img.mode != "RGB":
                img = img.convert(mode="RGB")
            
            inputs = processor(images=img, return_tensors="pt").to(blip_model.device)
            out = blip_model.generate(**inputs, max_length=50, num_beams=5)
            caption = processor.decode(out[0], skip_special_tokens=True)
            captions.append(caption)
            
            progress_bar.progress((i + 1) / len(images))
            time.sleep(0.1)  # Smooth progress animation
            
        except Exception as e:
            captions.append(f"Error generating caption: {str(e)}")
    
    status_text.empty()
    progress_bar.empty()
    return captions

def generate_story(captions, tone, length_label, creativity):
    if gemini_model is None:
        return "❌ Gemini model not available. Please check your API key."
    
    length_map = {
        "Short (200-300 words) 📝": (200, 300, 1000),
        "Medium (300-600 words) 📖": (300, 600, 1500),
        "Long (600-1000 words) 📚": (600, 1000, 2000)
    }
    min_words, max_words, max_tokens = length_map.get(length_label, (300, 600, 1500))

    prompt = f"""You are an expert storyteller. Create a {tone.split(' ')[0].lower()} narrative that creatively weaves together these image descriptions:

IMAGE DESCRIPTIONS:
{chr(10).join([f"📸 {cap}" for cap in captions])}

STORY REQUIREMENTS:
- Tone: {tone.split(' ')[0]}
- Length: {min_words}-{max_words} words
- Creativity level: {creativity}/1.0
- Create a cohesive, engaging narrative that naturally connects all images
- Include vivid descriptions and emotional depth
- Ensure smooth transitions between different scenes
- Output ONLY the story text, no titles or metadata

Let your imagination flow!"""

    try:
        with st.spinner("🧠 AI is crafting your story..."):
            response = gemini_model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    temperature=creativity,
                    top_p=0.95,
                    max_output_tokens=max_tokens
                )
            )
        
        # Improved response handling for Gemini
        if response and hasattr(response, 'text') and response.text:
            story_text = response.text.strip()
            word_count = len(story_text.split())
            if word_count < 50:
                return "⚠️ Story generated was too short. Please try again with different parameters."
            return story_text
        else:
            # Alternative extraction method
            try:
                if hasattr(response, 'candidates') and response.candidates:
                    candidate = response.candidates[0]
                    if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                        story_text = ''.join(part.text for part in candidate.content.parts if hasattr(part, 'text'))
                        if story_text:
                            return story_text.strip()
            except Exception as inner_e:
                return f"❌ Error extracting story: {str(inner_e)}"
            
            return "⚠️ No story generated. Please try again."
            
    except Exception as e:
        return f"❌ Error generating story: {str(e)}"

def create_pdf(story_text, images):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    w, h = A4

    # Title page
    c.setFillColorRGB(0.2, 0.2, 0.4)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(72, h - 150, "AI Generated Story")
    c.setFont("Helvetica", 14)
    c.drawString(72, h - 180, f"Tone: {tone.split(' ')[0]}")
    c.drawString(72, h - 200, f"Length: {length_label.split(' ')[0]}")
    c.drawString(72, h - 220, f"Generated on: {time.strftime('%Y-%m-%d %H:%M')}")
    
    # Story content
    c.showPage()
    styles = getSampleStyleSheet()
    story_style = ParagraphStyle(
        'StoryStyle',
        parent=styles['Normal'],
        fontSize=12,
        leading=16,
        spaceAfter=12,
    )
    
    story_content = Paragraph(story_text.replace('\n', '<br/>'), story_style)
    story_content.wrapOn(c, w - 144, h)
    story_content.drawOn(c, 72, h - 72)
    
    # Images page
    if images and include_images_in_pdf:
        c.showPage()
        c.setFont("Helvetica-Bold", 18)
        c.drawString(72, h - 72, "Original Images")
        
        y_position = h - 120
        for i, img in enumerate(images):
            if y_position < 200:  # New page if needed
                c.showPage()
                y_position = h - 72
                c.setFont("Helvetica-Bold", 18)
                c.drawString(72, h - 72, "Original Images (Continued)")
                y_position = h - 120
            
            img.thumbnail((300, 300))
            c.drawImage(ImageReader(img), 72, y_position - img.height, width=img.width, height=img.height)
            c.setFont("Helvetica", 10)
            c.drawString(72, y_position - img.height - 20, f"Image {i+1}")
            y_position -= img.height + 60

    c.save()
    buffer.seek(0)
    return buffer

def create_audio(story, lang="en"):
    try:
        # Limit story length for audio to avoid TTS issues
        if len(story) > 4000:
            story = story[:4000] + "... [story continues]"
            
        audio_bytes = io.BytesIO()
        tts = gTTS(text=story, lang=lang, slow=False)
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)
        return audio_bytes
    except Exception as e:
        st.error(f"Audio generation error: {e}")
        return None

# Generate Story Button
if uploaded_images:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("✨ Generate Magic Story", use_container_width=True, type="primary"):
            if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY":
                st.error("❌ Please set your Gemini API key in the code")
                st.stop()
            
            # Convert images
            pil_images = [Image.open(img) for img in uploaded_images]
            
            # Generate captions
            with st.status("🔍 Analyzing images...", expanded=True) as status:
                st.write("Generating captions for your images...")
                captions = get_captions(pil_images)
                status.update(label="✅ Captions generated!", state="complete")
            
            # Display captions
            st.markdown("""
            <div class="card">
                <h3>📝 Image Captions</h3>
                <p>AI-generated descriptions of your images:</p>
            </div>
            """, unsafe_allow_html=True)
            
            caption_cols = st.columns(2)
            for i, cap in enumerate(captions):
                with caption_cols[i % 2]:
                    st.markdown(f'<div class="caption-badge">{cap}</div>', unsafe_allow_html=True)
            
            # Generate story
            with st.status("📖 Crafting your story...", expanded=True) as status:
                st.write("Using AI to create a magical narrative...")
                story = generate_story(captions, tone, length_label, creativity)
                
                if story.startswith("❌") or story.startswith("⚠️"):
                    st.error(story)
                    st.stop()
                else:
                    status.update(label="✅ Story created!", state="complete")
            
            # Display story
            st.markdown("""
            <div class="story-container">
                <div style="text-align: center; margin-bottom: 2rem;">
                    <h2 style="color: #333; margin-bottom: 0.5rem;">✨ Your Generated Story</h2>
                    <div style="display: inline-flex; gap: 1rem; color: #666; font-size: 0.9rem;">
                        <span>🎭 {tone.split(' ')[0]}</span>
                        <span>📏 {len(story.split())} words</span>
                        <span>🕒 {time.strftime('%H:%M')}</span>
                    </div>
                </div>
                <div style="line-height: 1.8; color: #444; font-size: 1.1rem; text-align: justify;">
            """, unsafe_allow_html=True)
            
            st.write(story)
            
            st.markdown("</div></div>", unsafe_allow_html=True)
            
            # Export options
            st.markdown("""
            <div class="card">
                <h3>📤 Export Your Story</h3>
                <p>Download your story in different formats:</p>
            </div>
            """, unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                with st.spinner("Creating PDF document..."):
                    pdf_file = create_pdf(story, pil_images)
                    st.download_button(
                        "📄 Download PDF", 
                        data=pdf_file, 
                        file_name=f"magic_story_{tone.split(' ')[0].lower()}.pdf", 
                        mime="application/pdf",
                        use_container_width=True,
                        help="Download as beautifully formatted PDF"
                    )
            
            with col2:
                with st.spinner("Generating audio narration..."):
                    audio = create_audio(story, language)
                    if audio:
                        st.audio(audio, format="audio/mp3")
                        st.download_button(
                            "🔊 Download MP3", 
                            data=audio, 
                            file_name=f"magic_story_{tone.split(' ')[0].lower()}.mp3", 
                            mime="audio/mpeg",
                            use_container_width=True,
                            help="Download as audio file"
                        )

elif not uploaded_images:
    st.markdown("""
    <div class="card" style="text-align: center; padding: 4rem 2rem;">
        <h2 style="color: white; margin-bottom: 1rem;">🎨 Ready to Create Magic?</h2>
        <p style="color: #e0e7ff; font-size: 1.1rem; margin-bottom: 2rem;">
            Upload your images above and watch as AI transforms them into an enchanting story!
        </p>
        <div style="font-size: 4rem; margin-bottom: 2rem;">
            👆 📸 ✨
        </div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("""
<div style="text-align: center; margin-top: 4rem; padding: 2rem; color: #e0e7ff;">
    <p>Made with ❤️ using Streamlit, BLIP, and Gemini AI</p>
    <div style="display: flex; justify-content: center; gap: 1rem; margin-top: 1rem;">
        <small>✨ AI Storytelling</small>
        <small>🎨 Beautiful Design</small>
        <small>🚀 Powerful Technology</small>
    </div>
</div>
""", unsafe_allow_html=True)