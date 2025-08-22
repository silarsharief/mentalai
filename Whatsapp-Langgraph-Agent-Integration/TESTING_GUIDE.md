# 🤖 WhatsApp AI Agent - Testing & Usage Guide

## 📋 Overview

This guide covers how to test and use the WhatsApp AI Agent (Dr. Sofia) - a therapeutic AI assistant that can engage in natural conversations through WhatsApp, providing support and responses in both text and voice formats.

## 🏗️ System Architecture

```
WhatsApp User → WPPConnect Server → FastAPI Webhook → LangGraph AI Agent → PostgreSQL Database
                ↓
            WhatsApp Web
```

### Components:

- **WPPConnect Server**: WhatsApp Web integration (Node.js)
- **FastAPI Server**: Webhook handler and AI agent (Python)
- **LangGraph**: Stateful conversation management
- **GROQ API**: LLM for natural language processing
- **PostgreSQL**: Conversation history storage

## 🚀 Quick Start Testing

### 1. Start All Services

```bash
# Terminal 1: Start WPPConnect Server
cd wppconnect-server
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh"
nvm use
npm start

# Terminal 2: Start FastAPI Server
cd Whatsapp-Langgraph-Agent-Integration
source .venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Terminal 3: Start PostgreSQL (if not running)
docker-compose up -d
```

### 2. Verify Services Are Running

```bash
# Check FastAPI health
curl http://localhost:8000/health
# Expected: {"status":"healthy"}

# Check WPPConnect
curl http://localhost:21465/api-docs
# Expected: HTML response
```

### 3. Generate WhatsApp Token

```bash
curl -X POST http://localhost:21465/api/NERDWHATS_AMERICA/THISISMYSECURETOKEN/generate-token
```

### 4. Start WhatsApp Session & Get QR Code

```bash
curl -X POST http://localhost:21465/api/NERDWHATS_AMERICA/start-session \
  -H 'Authorization: Bearer YOUR_GENERATED_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"webhook": "http://localhost:8000/webhook", "waitQrCode": true}'
```

### 5. Connect WhatsApp

1. **Scan QR Code** with your phone's WhatsApp app
2. **Settings → Linked Devices → Link a Device**
3. **Point camera at QR code**

## 🧪 Testing the AI Agent

### Test 1: Webhook Message Processing

```bash
curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{
    "event": "onmessage",
    "isNewMsg": true,
    "type": "chat",
    "body": "Hello Dr. Sofia, I am feeling very anxious today and need some help",
    "session": "NERDWHATS_AMERICA",
    "sender": {"id": "1234567890@c.us", "isUser": true},
    "isGroupMsg": false
  }'
```

**Expected Response:**

```json
{ "status": "aggregating", "message": "Message received and being aggregated" }
```

### Test 2: Check AI Processing

```bash
# Check logs for AI response
tail -f uvicorn.log
```

**Expected Log Output:**

```
INFO - Processing aggregated messages for 1234567890@c.us: Hello Dr. Sofia...
INFO - Thread ID: [uuid]
Agent: [Therapeutic response from Dr. Sofia]
```

### Test 3: Verify Database Storage

```bash
# Check conversation count
docker exec whatsapp_ai_postgres psql -U whatsapp_user -d whatsapp_ai_db \
  -c "SELECT COUNT(*) as total_checkpoints FROM checkpoints;"

# View conversation history
python view_conversations.py
```

## 📱 Real WhatsApp Testing

### Prerequisites:

1. ✅ All services running
2. ✅ QR code scanned and WhatsApp connected
3. ✅ Token updated in `.env` file

### Test Flow:

1. **Send message** to connected WhatsApp number
2. **Wait 1-3 seconds** for processing
3. **Receive response** from Dr. Sofia
4. **Check conversation history** in database

## 🔧 Configuration Files

### Environment Variables (.env)

```env
# WPPConnect Configuration
WPPCONNECT_BASE_URL=http://localhost:21465
WPPCONNECT_SECRET_KEY=THISISMYSECURETOKEN
WPPCONNECT_SESSION_NAME=NERDWHATS_AMERICA
WPPCONNECT_TOKEN=your_generated_token

# GROQ Configuration
GROQ_API_KEY=your_groq_api_key

# Postgres Configuration
PSQL_USERNAME=whatsapp_user
PSQL_PASSWORD=whatsapp_password
PSQL_HOST=localhost
PSQL_PORT=5432
PSQL_DATABASE=whatsapp_ai_db
PSQL_SSLMODE=disable

# Whatsapp Configuration
WAIT_TIME=1
LANGUAGE=en
```

## 📊 Monitoring & Debugging

### Check Service Status

```bash
# Check running processes
ps aux | grep -E "(uvicorn|node)" | grep -v grep

# Check ports
lsof -i :8000  # FastAPI
lsof -i :21465 # WPPConnect
lsof -i :5432  # PostgreSQL
```

### View Logs

```bash
# FastAPI logs
tail -f uvicorn.log

# WPPConnect logs
tail -f wpp-prod.log

# Database logs
docker logs whatsapp_ai_postgres
```

### Database Queries

```bash
# Connect to database
docker exec -it whatsapp_ai_postgres psql -U whatsapp_user -d whatsapp_ai_db

# View tables
\dt

# Check conversation count
SELECT COUNT(*) FROM checkpoints;

# View recent conversations
SELECT thread_id, checkpoint_id FROM checkpoints ORDER BY checkpoint_id DESC LIMIT 5;
```

## 🛠️ Troubleshooting

### Common Issues

#### 1. "Can't link new devices at this time"

**Solution:**

- Remove unused linked devices in WhatsApp
- Wait a few minutes and try again
- Check if you have too many devices linked

#### 2. "404 Client Error: Not Found for url: send-message"

**Cause:** WhatsApp session not connected
**Solution:**

- Regenerate token and QR code
- Ensure WhatsApp is properly linked
- Check session status

#### 3. "Connection refused" errors

**Solution:**

- Restart services
- Check if ports are in use: `lsof -i :PORT`
- Kill conflicting processes

#### 4. Database connection issues

**Solution:**

- Ensure PostgreSQL container is running
- Check credentials in `.env`
- Verify database exists

### Reset Everything

```bash
# Kill all services
pkill -f "uvicorn main:app"
pkill -f "node.*server"
docker stop whatsapp_ai_postgres

# Clear database (WARNING: Deletes all conversations)
docker exec whatsapp_ai_postgres psql -U whatsapp_user -d whatsapp_ai_db -c "
DO \$\$
BEGIN
  EXECUTE format('DELETE FROM checkpoint_blobs');
  EXECUTE format('DELETE FROM checkpoint_migrations');
  EXECUTE format('DELETE FROM checkpoint_writes');
  EXECUTE format('DELETE FROM checkpoints');
END \$\$;"

# Restart services
# (Follow Quick Start steps above)
```

## 📈 Performance Testing

### Load Testing

```bash
# Send multiple messages rapidly
for i in {1..10}; do
  curl -X POST http://localhost:8000/webhook \
    -H "Content-Type: application/json" \
    -d "{\"event\": \"onmessage\", \"isNewMsg\": true, \"type\": \"chat\", \"body\": \"Test message $i\", \"session\": \"NERDWHATS_AMERICA\", \"sender\": {\"id\": \"1234567890@c.us\", \"isUser\": true}, \"isGroupMsg\": false}" &
done
```

### Response Time Monitoring

```bash
# Time webhook response
time curl -X POST http://localhost:8000/webhook \
  -H "Content-Type: application/json" \
  -d '{"event": "onmessage", "isNewMsg": true, "type": "chat", "body": "Test", "session": "NERDWHATS_AMERICA", "sender": {"id": "1234567890@c.us", "isUser": true}, "isGroupMsg": false}'
```

## 🔒 Security Considerations

### API Security

- ✅ WPPConnect uses token-based authentication
- ✅ Webhook endpoints validate message format
- ✅ Database credentials are environment variables

### Data Privacy

- ✅ Conversations stored in local PostgreSQL
- ✅ No data sent to external services (except GROQ API)
- ✅ User messages are processed securely

## 📝 Testing Checklist

### Pre-Testing

- [ ] All services running
- [ ] Environment variables configured
- [ ] GROQ API key valid
- [ ] PostgreSQL container healthy

### Basic Functionality

- [ ] Webhook receives messages
- [ ] AI agent processes messages
- [ ] Responses generated
- [ ] Conversations stored in database

### WhatsApp Integration

- [ ] QR code generated
- [ ] WhatsApp connected
- [ ] Messages sent to WhatsApp
- [ ] Responses received from WhatsApp

### Advanced Features

- [ ] Voice message transcription
- [ ] Conversation history persistence
- [ ] Multiple user support
- [ ] Error handling

## 🎯 Success Criteria

✅ **System Working When:**

- Webhook responds with `{"status":"aggregating"}`
- AI generates therapeutic responses
- Conversations stored in PostgreSQL
- WhatsApp receives responses (when connected)
- No critical errors in logs

## 📞 Support

If you encounter issues:

1. Check the troubleshooting section
2. Review logs for error messages
3. Verify all services are running
4. Test with the provided curl commands
5. Reset and restart if necessary

---

**Happy Testing! 🚀**
