# 🎬 AI Text-to-Video Generator - FREE VERSION

A professional text-to-video web application using **100% FREE** AI models - Groq AI for prompt engineering and Hugging Face for video generation.

## 🎉 NEW: Now Using FREE Hugging Face Model!

**No more paid APIs or 403 errors!** This project now uses completely free, open-source models.

### What Changed:
- ❌ **Before**: Runway API (Paid, Required Credits, Got 403 Error)
- ✅ **After**: Hugging Face API (100% FREE, No Payment Required)

## ✨ Features

- **🎯 Free AI Prompt Engineering**: Groq's LLaMA 3.3 70B transforms simple text into cinematic prompts
- **🎥 Free Video Generation**: Hugging Face's damo-vilab/text-to-video-ms-1.7b model
- **🌐 Beautiful Web Interface**: Modern, responsive UI with real-time updates
- **💰 Zero Cost**: No API credits, no payment required
- **🚀 Easy Setup**: Works out of the box

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

The API keys are already configured in the `.env` file:
- **Groq API Key**: For prompt engineering
- **Runway API Key**: For video generation

### 3. Run the Application

```bash
python text_to_video.py
```

## Usage

1. Run the script
2. Enter your video idea when prompted (e.g., "a cat playing piano")
3. Wait for the prompt engineering (via Groq)
4. Wait for video generation (via Runway - typically 1-3 minutes)
5. The video will be automatically downloaded to the `output/` folder

## Example

```
Enter your video idea:
> a sunset over ocean waves

🎬 Engineering cinematic prompt from: 'a sunset over ocean waves'

✨ Cinematic Prompt Generated:
A wide cinematic shot captures the golden sun slowly descending toward the horizon 
over a vast ocean, with gentle waves rolling rhythmically toward the shore, the 
camera slowly panning right to reveal the full breadth of the seascape, warm 
orange and pink hues reflecting off the water's surface, soft natural lighting 
creating a serene and peaceful atmosphere, with smooth motion and professional 
framing showcasing the beauty of the sunset in high-definition clarity.

🎥 Generating video with Runway API...
✅ Generation started. Task ID: xxx
⏳ Waiting for video generation to complete...
🎉 Video generated successfully!
📹 Video saved to: output/output_video.mp4
```

## Technical Details

- **Prompt Model**: LLaMA 3.3 70B Versatile (via Groq)
- **Video Model**: Runway Gen-3 Alpha Turbo
- **Video Duration**: 5-10 seconds
- **Resolution**: High-definition
- **Aspect Ratio**: 16:9
- **Output Format**: MP4

## Project Structure

```
Text-To-Video/
├── text_to_video.py      # Main application
├── requirements.txt       # Python dependencies
├── .env                   # API keys (DO NOT COMMIT)
├── .gitignore            # Git ignore rules
├── README.md             # This file
└── output/               # Generated videos folder
```

## Notes

- Video generation typically takes 1-3 minutes
- The script polls the Runway API every 10 seconds to check status
- Generated videos are saved with timestamp in the `output/` folder
- Keep your API keys secure and never commit the `.env` file to version control

## Troubleshooting

If you encounter issues:

1. **API Key Errors**: Verify your API keys in the `.env` file
2. **Connection Issues**: Check your internet connection
3. **Generation Failures**: Some prompts may fail - try rephrasing your idea
4. **Installation Issues**: Ensure Python 3.8+ is installed

## License

This project is for educational and personal use.
