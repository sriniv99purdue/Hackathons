# 🚀 DemoBuddy Quick Start Guide

Get DemoBuddy running in less than 5 minutes!

## ⚡ Super Fast Setup

### 1. Clone the Repository
```bash
git clone https://github.com/sriniv99purdue/Hackathons.git
cd Hackathons
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Keys
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API keys
# - OpenRouter API key: https://openrouter.ai/keys (REQUIRED)
# - ElevenLabs API key: https://elevenlabs.io/ (optional)
```

### 4. Run the App
```bash
streamlit run app.py
```

### 5. Open Your Browser
Navigate to: `http://localhost:8501`

---

## 🎯 Quick Demo Test

Want to see DemoBuddy in action immediately? Try these steps:

### Option 1: Use a Sample GitHub URL
1. Paste this URL: `https://github.com/streamlit/streamlit`
2. Click "Fetch README"
3. Click "Generate Complete Demo"
4. Watch the magic happen! ✨

### Option 2: Use Sample Text
Paste this sample README:
```
# AutoScheduler Pro

AutoScheduler Pro is an AI-powered calendar assistant that automatically schedules meetings based on your preferences and availability.

## Features
- Smart meeting scheduling
- Calendar integration
- Email reminders
- Team coordination

## Tech Stack
- Python, FastAPI
- OpenAI GPT-4
- Google Calendar API
```

Then click "Generate Complete Demo"

---

## 🔑 Getting API Keys

### OpenRouter (Required)
1. Go to https://openrouter.ai/
2. Sign up for a free account
3. Navigate to https://openrouter.ai/keys
4. Create a new API key
5. Copy and paste into your `.env` file

**Cost**: ~$0.10-0.50 per demo generation

### ElevenLabs (Optional)
1. Go to https://elevenlabs.io/
2. Sign up for a free account
3. Go to your profile settings
4. Copy your API key
5. Paste into your `.env` file

**Free tier**: 10,000 characters/month (enough for ~20 demos)

---

## 📱 What You'll See

After clicking "Generate Complete Demo", you'll get:

1. **Summary Tab**
   - Project title and tagline
   - Elevator pitch
   - Key bullet points
   - Download as JSON

2. **Slide Tab**
   - Professional 1280x720px slide
   - Download as PNG

3. **Narration Tab**
   - 60-second demo script
   - Voice audio (if ElevenLabs key provided)
   - Download as MP3

4. **Q&A Agent Tab**
   - Ask questions about the project
   - Get AI-powered answers

---

## 🐛 Troubleshooting

### "ModuleNotFoundError"
```bash
# Make sure you installed dependencies
pip install -r requirements.txt
```

### "API Key Error"
- Check that you copied your API keys correctly
- Make sure there are no extra spaces
- Verify keys are active on the provider's website

### "Port 8501 already in use"
```bash
# Kill existing Streamlit process
pkill -f streamlit

# Or use a different port
streamlit run app.py --server.port 8502
```

### Slow Generation
- First run may take 30-60 seconds (downloading ML models)
- Subsequent runs are much faster (~15-30 seconds)

---

## 💡 Pro Tips

1. **Use detailed READMEs** - More content = better demos
2. **Include sections** - Problem, solution, tech stack work best
3. **Save API credits** - Test with the same repo multiple times
4. **Download assets** - All outputs are downloadable
5. **Try the Q&A** - Ask "What problem does this solve?" or "How does it work?"

---

## 🎥 For Judges

Testing DemoBuddy for Build-a-thon 2025? Here's the fastest way:

1. **Use our sample project**: Paste the URL `https://github.com/sriniv99purdue/Hackathons`
2. Click "Fetch README" → "Generate Complete Demo"
3. Explore all 4 tabs to see:
   - AI-generated summary ✅
   - Professional slide ✅
   - Voice narration ✅
   - Live Q&A agent ✅

**Total time**: ~60 seconds from URL to complete demo package

---

## 📞 Need Help?

- **GitHub Issues**: https://github.com/sriniv99purdue/Hackathons/issues
- **Documentation**: See README.md
- **Demo Video**: [Link to YouTube demo]

---

**Happy demo generating! 🎬**
