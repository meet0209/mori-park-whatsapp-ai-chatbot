import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Gemini API Configuration
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
GEMINI_MODEL = 'gemini-2.5-flash'  # Free tier model

# Inactivity Settings
# Inactivity timer settings (in minutes)
INACTIVITY_TIMEOUT_MINUTES = 1  # Temporarily set to 1 minute for testing
FOLLOW_UP_MESSAGE = "Hi! Are you still interested in Mori Park? I'm here if you have any questions! 😊"

# FAQ File Path
FAQ_FILE_PATH = "Mori Park question.xlsx"

# Logging
LOG_ENABLED = True
