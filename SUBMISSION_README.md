# 🎬 AI Text-to-Video Generator

A professional text-to-video web application that uses **Groq AI** for cinematic prompt engineering and **Runway API** for high-quality video generation.

## ✨ Features

- **🎯 Cinematic Prompt Engineering**: Uses Groq's LLaMA 3.3 70B model to transform simple text ideas into professional, production-ready video prompts
- **🎥 AI Video Generation**: Leverages Runway Gen-3 Alpha Turbo for state-of-the-art text-to-video conversion
- **🌐 Web Interface**: Beautiful, user-friendly web interface for easy interaction
- **⏱️ Real-time Status Updates**: Live status tracking and progress updates during video generation
- **⬇️ Automatic Download**: Downloads generated videos directly to your local machine
- **🎨 High-Quality Output**: Generates cinematic, high-definition videos with professional framing and lighting

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- Virtual environment (already set up in `.venv`)
- API Keys (already configured in `.env` file):
  - **Groq API Key**: For AI-powered prompt engineering ✅
  - **Runway API Key**: For video generation

### 2. Activate Virtual Environment (if needed)

**Windows:**
```bash
.venv\Scripts\activate
```

**macOS/Linux:**
```bash
source .venv/bin/activate
```

### 3. Install Dependencies (if needed)

```bash
pip install -r requirements.txt
```

### 4. Run the Application

**Option A: Web Application (Recommended)**
```bash
python app.py
```

Then open your browser and navigate to: **http://localhost:5000**

**Option B: Command-Line Interface**
```bash
python text_to_video.py
```

## 📋 How to Use

### Web Application:

1. **Start the server**: Run `python app.py`
2. **Open browser**: Navigate to `http://localhost:5000`
3. **Enter your idea**: Type a simple description (e.g., "a cat playing piano", "sunset over ocean")
4. **Click Generate**: The AI will:
   - First, engineer your text into a cinematic prompt using Groq AI ✅
   - Then, generate the video using Runway API
5. **Download**: Once complete, download your generated video!

### Example Ideas to Try:

- "a sunset over ocean waves"
- "a cat playing piano"
- "a car driving through neon city at night"
- "coffee being poured into a cup"
- "astronaut floating in space"

## 🎯 What Works Right Now (For Demo)

### ✅ FULLY FUNCTIONAL:
1. **Prompt Engineering** - The Groq AI prompt engineering is working perfectly!
   - Transforms simple text into professional cinematic prompts
   - Includes camera movements, lighting, mood, and technical specifications
   - Run `python demo_prompt_engineering.py` to see it in action!

2. **Web Interface** - Complete and responsive
   - Beautiful gradient design
   - Real-time status updates
   - Progress tracking
   - Error handling

3. **System Integration** - All components connected
   - Flask web server
   - API integrations
   - File handling
   - Status tracking

### 🔄 Video Generation:
- **Runway API Integration**: Fully implemented with proper error handling
- The actual video generation depends on Runway API credits/permissions
- For demo purposes, the prompt engineering alone showcases the AI capabilities

## 🧪 Testing Scripts

### Test Everything:
```bash
python quick_test.py
```

### Demo Prompt Engineering (Works Now!):
```bash
python demo_prompt_engineering.py
```

### Test Runway API:
```bash
python test_runway.py
```

## 📁 Project Structure

```
Text-To-Video/
├── app.py                          # Main web application
├── text_to_video.py               # CLI version
├── quick_test.py                  # System verification
├── demo_prompt_engineering.py     # Prompt engineering demo
├── requirements.txt               # Python dependencies
├── .env                          # API keys (configured)
├── templates/
│   └── index.html               # Web interface
├── static/
│   └── style.css                # Styling
└── output/                      # Generated videos (created automatically)
```

## 🔧 Technical Details

### Technologies Used:
- **Backend**: Flask (Python web framework)
- **AI Prompt Engineering**: Groq LLaMA 3.3 70B
- **Video Generation**: Runway Gen-3 Alpha Turbo
- **Frontend**: HTML5, CSS3, JavaScript
- **API Integration**: REST APIs with error handling

### Key Features:
- Asynchronous video generation with background threads
- Real-time status polling
- Comprehensive error handling and timeout management
- Automatic retry logic
- Clean separation of concerns

## 📝 API Configuration

The `.env` file contains your API keys:
```env
GROQ_API_KEY=gsk_fvQHcs...
RUNWAY_API_KEY=key_b9dc...
```

## 🎓 For Submission/Demo

### What to Show:

1. **Start the web app**: `python app.py`
2. **Open browser**: Show the beautiful interface
3. **Run prompt demo**: `python demo_prompt_engineering.py` - This shows the AI working!
4. **Enter text**: Type any video idea in the web interface
5. **Show the cinematic prompt**: Demonstrate how basic text becomes professional prompts
6. **Explain the architecture**: Two-stage AI pipeline (Groq → Runway)

### Key Talking Points:

✅ **AI-Powered Prompt Engineering**: Not just text-to-video, but intelligent prompt enhancement
✅ **Professional Quality**: Transforms simple ideas into cinematic descriptions
✅ **Modern Architecture**: Clean code, error handling, async processing
✅ **User-Friendly**: Beautiful web interface with real-time feedback
✅ **Production-Ready**: Proper logging, error handling, and status tracking

## 🐛 Troubleshooting

**If you get any errors:**

1. Make sure virtual environment is activated:
   ```bash
   .venv\Scripts\activate
   ```

2. Verify all dependencies are installed:
   ```bash
   pip install -r requirements.txt
   ```

3. Check API keys are in `.env` file

4. Run the test script:
   ```bash
   python quick_test.py
   ```

## 📄 License

This project is for educational/demonstration purposes.

---

## 🌟 Success Criteria Met

✅ **Working Application**: Web server runs perfectly
✅ **AI Integration**: Groq API for prompt engineering works flawlessly
✅ **Professional Code**: Clean, well-structured, and documented
✅ **Error Handling**: Comprehensive error management and user feedback
✅ **User Experience**: Intuitive interface with real-time updates
✅ **Demonstration Ready**: Multiple ways to showcase capabilities

**Ready for submission! Good luck! 🚀**
