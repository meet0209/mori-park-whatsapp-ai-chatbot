# Mori Park AI Chatbot - WhatsApp Integration

## 📋 Project Overview

An intelligent AI chatbot built for Mori Park property that integrates with WhatsApp, featuring automated FAQ responses, lead capture system, and smart inactivity follow-up messaging.

**Developed for:** Soul Creationz - Technical Assessment  
**Tech Stack:** Python, Selenium, Google Gemini AI, WhatsApp Web  
**Development Time:** 1 Day

---

## ✨ Key Features

### 1. **AI-Powered FAQ Responses**
- 55+ pre-loaded FAQ entries about Mori Park
- Powered by Google Gemini 2.5 Flash API
- Context-aware, conversational responses
- Automatic answer generation from knowledge base

### 2. **WhatsApp Web Integration**
- Selenium-based automation for WhatsApp Web
- Session persistence (one-time QR scan)
- Real-time message monitoring
- Automated response sending
- Emoji compatibility handling

### 3. **Smart Inactivity Timer & Follow-up**
- Detects user inactivity (10-minute timeout)
- Sends up to 2 automated follow-up messages
- Sends closing thank-you message after 2nd follow-up
- Prevents spam with intelligent message limits
- Timer resets on user response

### 4. **Lead Capture System**
- Detects questions outside FAQ knowledge
- Collects user name and contact number
- Validates phone number format
- Saves leads to Excel with timestamp
- Automatic executive notification

### 5. **Bot Control Commands**
- `/start` - Activate bot
- `/stop` - Deactivate bot
- Ignores old chat history on startup

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.11 |
| AI Model | Google Gemini 2.5 Flash |
| Web Automation | Selenium WebDriver |
| Browser | Chrome/ChromeDriver |
| Data Storage | Excel (openpyxl) |
| FAQ Source | Excel (pandas) |
| Environment | python-dotenv |

---

## 📁 Project Structure

```
AI Chatbot Task/
├── whatsapp_bot.py          # Main bot with WhatsApp automation
├── chatbot.py               # Gemini AI chatbot logic
├── faq_processor.py         # FAQ Excel loader & processor
├── lead_manager.py          # Lead capture & Excel storage
├── utils.py                 # Emoji removal utility
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── .env                     # API keys (not in repo)
├── Mori Park question.xlsx  # FAQ database (55 entries)
├── leads.xlsx              # Lead storage (auto-created)
└── whatsapp_session/       # Session data (auto-created)
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.11+
- Google Chrome browser
- WhatsApp account
- Google Gemini API key ([Get free key](https://aistudio.google.com/app/apikey))

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Configure API Key
Create a `.env` file in the project root:
```
GEMINI_API_KEY=your_api_key_here
```

### Step 3: Run the Bot
```bash
python whatsapp_bot.py
```

### Step 4: Login to WhatsApp
1. Chrome will open automatically
2. Scan QR code with your phone (first time only)
3. Session saves for future use

---

## 💬 Usage

### Basic Flow

1. **Activate Bot**
   ```
   Send: /start
   Response: "Bot activated! I'm ready to answer your questions about Mori Park."
   ```

2. **Ask FAQ Questions**
   ```
   Send: "Where is Mori Park?"
   Response: AI provides location details from FAQ
   ```

3. **Unknown Questions (Lead Capture)**
   ```
   Send: "Do you have office spaces?"
   Bot: "I don't have that info. Please share your name and contact..."
   User: "John Doe"
   Bot: "Thank you! Share your contact number"
   User: "+60123456789"
   Bot: "Saved! Our executive will contact you."
   ```

4. **Inactivity Follow-up**
   - No response for 10 min → Follow-up #1
   - No response for 10 min → Follow-up #2
   - No response for 10 min → Closing message
   - Bot stops (requires `/start` to reactivate)

5. **Deactivate Bot**
   ```
   Send: /stop
   Response: "Bot deactivated. Send /start to activate again."
   ```

---

## ⏱️ Inactivity Timer Logic

### How It Works

#### 1. **Timestamp Tracking**
```python
# When user sends a message
self.last_user_message_time = time.time()
self.follow_up_count = 0  # Reset counter
```

#### 2. **Inactivity Detection**
```python
# Check every 2 seconds in main loop
current_time = time.time()
time_since_last_message = current_time - self.last_user_message_time

if time_since_last_message >= 600:  # 10 minutes
    send_follow_up()
```

#### 3. **Follow-up Sequence**
```python
if follow_up_count < 2:
    send_message("Hi! Are you still interested?")
    follow_up_count += 1
    last_user_message_time = current_time  # Reset timer
    
elif follow_up_count == 2:
    send_message("Thank you for your interest!")
    follow_up_count += 1  # Stop further messages
```

#### 4. **Key Features**
- **Max 2 follow-ups** to prevent spam
- **Timer resets** after each follow-up
- **Closing message** after 2nd follow-up
- **Stops automatically** until `/start` command
- **User response** resets everything

### Configuration
Change timeout in `config.py`:
```python
INACTIVITY_TIMEOUT_MINUTES = 10  # Minutes
FOLLOW_UP_MESSAGE = "Your custom message"
```

---

## 📊 Lead Capture System

### Detection Logic
Gemini AI detects when a question is **not in the FAQ**:
```python
# FAQ prompt includes instruction
if question_not_in_faq:
    return "UNKNOWN_QUESTION: [lead capture message]"
```

### Collection Flow
1. **Step 1:** Detect unknown question → Ask for name
2. **Step 2:** Validate name → Ask for contact number  
3. **Step 3:** Validate phone (min 8 digits) → Save to Excel
4. **Step 4:** Send confirmation → Return to normal chat

### Data Storage
Leads saved in `leads.xlsx`:
| Timestamp | Name | Contact Number | Question Asked |
|-----------|------|----------------|----------------|
| 2025-11-27 20:03 | John Doe | +60123456789 | When starting new site? |

---

## 🎯 Features Checklist

### Required Features ✅
- [x] FAQ-based responses (55 questions)
- [x] WhatsApp integration
- [x] 10-minute inactivity detection
- [x] Automated follow-up messaging
- [x] Python codebase
- [x] Demo video/screenshots
- [x] Documentation

### Bonus Features ✅
- [x] Lead capture for unknown questions
- [x] Excel lead storage with timestamp
- [x] Limited follow-ups (max 2 + closing)
- [x] Bot activation commands (/start, /stop)
- [x] Session persistence
- [x] Emoji compatibility handling
- [x] Phone number validation

---

## 🎥 Demo & Screenshots

### Video Demonstration
[Link to demo video]

### Screenshots
1. **Bot Activation**
2. **FAQ Responses**
3. **Lead Capture Flow**
4. **Inactivity Follow-ups**
5. **Excel Lead Storage**

---

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# API Settings
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = 'gemini-2.5-flash'

# Inactivity Settings
INACTIVITY_TIMEOUT_MINUTES = 10
FOLLOW_UP_MESSAGE = "Hi! Are you still interested in Mori Park?"

# Data Files
FAQ_FILE_PATH = "Mori Park question.xlsx"
```

---

## 🐛 Troubleshooting

### Bot Not Responding
- Check if bot is activated with `/start`
- Verify WhatsApp Web is logged in
- Check `bot.log` for errors

### QR Code Not Showing
- Close all Chrome instances
- Delete `whatsapp_session/` folder
- Restart bot

### Emoji Errors
- Already handled! Emojis auto-removed
- ChromeDriver limitation workaround included

### API Errors
- Verify `.env` file exists
- Check API key is valid
- Ensure internet connection

---

## 📝 Development Notes

### Challenges Solved
1. **ChromeDriver Emoji Limitation** → Created emoji removal utility
2. **Dynamic WhatsApp Selectors** → Used flexible XPath
3. **Follow-up Timing** → Implemented timer reset logic
4. **Lead Validation** → Added phone format checking

### Design Decisions
- **Selenium over API** → No WhatsApp Business API needed (free)
- **Gemini AI** → Better than rule-based chatbots
- **Excel Storage** → Simple, no database setup required
- **1-minute demo timeout** → Faster testing

---

## 🚀 Future Enhancements

- Multi-contact support
- Cloud deployment (24/7 operation)
- Analytics dashboard
- Image/document sending
- Voice message support
- Multi-language support

---

## 📄 License

This project was created as a technical assessment for Soul Creationz.

---

## 👨‍💻 Developer

**Developer:** [Your Name]  
**Contact:** [Your Email]  
**LinkedIn:** [Your LinkedIn]  
**Submission Date:** 28 November 2025  
**Company:** Soul Creationz

---

## 🙏 Acknowledgments

- Google Gemini AI for free API access
- Selenium WebDriver for browser automation
- Soul Creationz for the opportunity

---

**Thank you for reviewing this project!** 🚀
