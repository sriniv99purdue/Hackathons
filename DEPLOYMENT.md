# DemoBuddy Deployment Guide

## 🚀 Quick Deploy on Replit

1. **Fork/Import this repository to Replit**
   - Go to [Replit](https://replit.com)
   - Click "Create Repl" → "Import from GitHub"
   - Paste this repository URL

2. **Configure Secrets**
   - Click on "Secrets" (lock icon) in the left sidebar
   - Add the following secrets:
     ```
     OPENROUTER_API_KEY=your_key_here
     ELEVENLABS_API_KEY=your_key_here
     ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Application**
   ```bash
   streamlit run app.py --server.port 8080
   ```

5. **Access Your App**
   - Replit will provide a public URL
   - Share this URL for live demos!

---

## 🌐 Deploy on Akash Cloud (Decentralized Hosting)

### Prerequisites
- Akash CLI installed
- AKT tokens for deployment
- Docker installed locally

### Step 1: Create Dockerfile

```Dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Step 2: Create deploy.yaml for Akash

```yaml
---
version: "2.0"

services:
  demobuddy:
    image: your-dockerhub-username/demobuddy:latest
    env:
      - OPENROUTER_API_KEY=your_key
      - ELEVENLABS_API_KEY=your_key
    expose:
      - port: 8501
        as: 80
        to:
          - global: true

profiles:
  compute:
    demobuddy:
      resources:
        cpu:
          units: 1
        memory:
          size: 2Gi
        storage:
          size: 5Gi

  placement:
    akash:
      attributes:
        host: akash
      signedBy:
        anyOf:
          - akash1365yvmc4s7awdyj3n2sav7xfx76adc6dnmlx63
      pricing:
        demobuddy:
          denom: uakt
          amount: 1000

deployment:
  demobuddy:
    akash:
      profile: demobuddy
      count: 1
```

### Step 3: Build and Push Docker Image

```bash
docker build -t your-dockerhub-username/demobuddy:latest .
docker push your-dockerhub-username/demobuddy:latest
```

### Step 4: Deploy to Akash

```bash
# Create deployment
akash tx deployment create deploy.yaml --from your-wallet --chain-id akashnet-2

# Get bids
akash query market bid list --owner your-address

# Create lease
akash tx market lease create --dseq DEPLOYMENT_SEQUENCE --from your-wallet

# Get service status
akash provider lease-status --dseq DEPLOYMENT_SEQUENCE --from your-wallet
```

---

## 🐳 Local Docker Deployment

### Using Docker Compose

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  demobuddy:
    build: .
    ports:
      - "8501:8501"
    environment:
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - ELEVENLABS_API_KEY=${ELEVENLABS_API_KEY}
    volumes:
      - .:/app
    command: streamlit run app.py --server.port=8501 --server.address=0.0.0.0
```

Run with:
```bash
docker-compose up
```

---

## 📱 Environment Variables

Make sure these are set in your deployment environment:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENROUTER_API_KEY` | Yes | API key for NVIDIA Nemotron models |
| `ELEVENLABS_API_KEY` | Optional | API key for voice narration (feature disabled if not set) |

---

## 🔧 Troubleshooting

### Issue: "Module not found" errors
**Solution**: Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: "API key not found"
**Solution**: Check that environment variables are set correctly:
```bash
echo $OPENROUTER_API_KEY
echo $ELEVENLABS_API_KEY
```

### Issue: Streamlit not accessible
**Solution**: Make sure you're using the correct host and port:
```bash
streamlit run app.py --server.port=8501 --server.address=0.0.0.0
```

### Issue: Font errors in slide generation
**Solution**: Install DejaVu fonts (Linux):
```bash
apt-get update && apt-get install -y fonts-dejavu-core
```

---

## 🌟 Production Considerations

1. **Rate Limiting**: Implement API rate limiting to avoid excessive costs
2. **Caching**: Cache generated demos to avoid regenerating for the same repo
3. **Security**: Never commit API keys to version control
4. **Monitoring**: Use logging to track API usage and errors
5. **Scaling**: Consider using Redis for session management if scaling horizontally

---

## 📊 Resource Requirements

### Minimum
- CPU: 1 core
- RAM: 2 GB
- Storage: 5 GB
- Network: Stable internet for API calls

### Recommended
- CPU: 2 cores
- RAM: 4 GB
- Storage: 10 GB
- Network: High-speed connection for faster generation

---

## 🎓 Next Steps

After deployment:
1. Test with sample GitHub repositories
2. Monitor API usage and costs
3. Collect feedback from users
4. Iterate on features based on usage patterns

---

For more help, see the main [README.md](README.md) or open an issue on GitHub.
