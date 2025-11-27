import os
import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from chatbot import MoriParkChatbot
from utils import remove_emojis
from lead_manager import LeadManager
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("bot.log"),
        logging.StreamHandler()
    ]
)

class WhatsAppBot:
    def __init__(self):
        self.driver = None
        self.chatbot = MoriParkChatbot()
        self.last_processed_message = None
        self.target_contact = "Meet"  # The contact to monitor
        self.bot_active = False  # Bot starts inactive, needs /start command
        
        # Inactivity timer variables
        self.last_user_message_time = None  # Timestamp of last message from user
        self.follow_up_sent = False  # Flag to prevent duplicate follow-ups
        self.inactivity_timeout = config.INACTIVITY_TIMEOUT_MINUTES * 60  # Convert to seconds
        self.follow_up_count = 0  # Track how many follow-ups sent
        self.max_follow_ups = 2  # Maximum follow-ups before closing
        
        # Lead capture variables
        self.collecting_lead = False  # Are we collecting lead info?
        self.lead_data = {}  # Temporary storage for name, number
        self.pending_question = ""  # The unknown question asked
        self.lead_manager = LeadManager("C:\\Users\\Meet\\.gemini\\AI Chatbot Task\\leads.xlsx")
        
    def setup_driver(self):
        """Setup Chrome WebDriver with persistent session"""
        chrome_options = Options()
        
        # Path to save session data
        session_path = os.path.join(os.getcwd(), "whatsapp_session")
        chrome_options.add_argument(f"user-data-dir={session_path}")
        
        # Additional options to make it stable
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-infobars")
        chrome_options.add_argument("--disable-extensions")
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logging.info("Chrome Driver initialized successfully")
            return True
        except Exception as e:
            logging.error(f"Error initializing Chrome Driver: {e}")
            return False

    def wait_for_login(self):
        """Wait for user to log in (scan QR code)"""
        logging.info("Waiting for login... Please scan QR code if needed.")
        try:
            # Wait for the chat list to appear (indicator of successful login)
            WebDriverWait(self.driver, 60).until(
                EC.presence_of_element_located((By.ID, "pane-side"))
            )
            logging.info("Login successful!")
            return True
        except Exception as e:
            logging.error(f"Login timeout or error: {e}")
            return False

    def open_chat(self, contact_name):
        """Search for and open a specific chat"""
        logging.info(f"Searching for contact: {contact_name}")
        try:
            # 1. Find search box
            search_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, '//div[@contenteditable="true"][@data-tab="3"]'))
            )
            search_box.clear()
            search_box.send_keys(contact_name)
            time.sleep(2)  # Wait for results
            
            # 2. Click on the contact in search results
            contact_xpath = f'//span[@title="{contact_name}"]'
            contact_element = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, contact_xpath))
            )
            contact_element.click()
            logging.info(f"Opened chat with {contact_name}")
            time.sleep(2)  # Wait for chat to load
            return True
        except Exception as e:
            logging.error(f"Could not open chat with {contact_name}: {e}")
            # Fallback: Check if chat is already open
            return self.is_chat_open(contact_name)

    def is_chat_open(self, contact_name):
        """Check if the specific chat is currently open"""
        try:
            # Look for the header title
            header_xpath = f'//header//span[@title="{contact_name}"]'
            self.driver.find_element(By.XPATH, header_xpath)
            logging.info(f"Chat with {contact_name} is already open")
            return True
        except:
            return False

    def get_last_incoming_message(self):
        """Get the text of the last incoming message"""
        try:
            # Find all incoming messages
            incoming_msgs = self.driver.find_elements(By.XPATH, '//div[contains(@class, "message-in")]')
            
            if not incoming_msgs:
                return None
            
            last_msg_container = incoming_msgs[-1]
            
            # Extract text from the message container
            try:
                text_element = last_msg_container.find_element(By.CSS_SELECTOR, "span.selectable-text")
                return text_element.text
            except:
                # Fallback: try getting all text
                return last_msg_container.text.split('\n')[0]
                
        except Exception as e:
            return None

    def send_message(self, message):
        """Type and send a message"""
        try:
            # Remove emojis from message (ChromeDriver BMP limitation)
            clean_message = remove_emojis(message)
            
            # Find input box
            input_box = self.driver.find_element(By.XPATH, '//div[@contenteditable="true"][@role="textbox"][@data-tab="10"]')
            
            # Type message (handle newlines)
            for line in clean_message.split('\n'):
                input_box.send_keys(line)
                input_box.send_keys(Keys.SHIFT + Keys.ENTER)
            
            # Send
            input_box.send_keys(Keys.ENTER)
            logging.info(f"Sent message: {clean_message[:50]}...")
            return True
        except Exception as e:
            logging.error(f"Error sending message: {e}")
            return False

    def check_inactivity(self):
        """Check if user has been inactive and send follow-up if needed"""
        if not self.bot_active:
            return
        
        if self.last_user_message_time is None:
            return
        
        # Calculate time since last user message
        current_time = time.time()
        time_since_last_message = current_time - self.last_user_message_time
        
        # Check if user has been inactive for the timeout period
        if time_since_last_message >= self.inactivity_timeout and not self.follow_up_sent:
            
            # Check if we've reached the max follow-up limit
            if self.follow_up_count < self.max_follow_ups:
                # Send regular follow-up
                logging.info(f"User inactive for {self.inactivity_timeout/60} minutes. Sending follow-up #{self.follow_up_count + 1}...")
                follow_up_message = config.FOLLOW_UP_MESSAGE
                self.send_message(follow_up_message)
                self.follow_up_count += 1
                
                # Reset timer for next follow-up
                self.last_user_message_time = current_time  # Reset timer
                self.follow_up_sent = False  # Allow next follow-up check
                
            elif self.follow_up_count == self.max_follow_ups:
                # Send closing thank you message after 2nd follow-up
                logging.info("Maximum follow-ups reached. Sending closing message...")
                closing_message = "Thank you for your interest in Mori Park! Feel free to reach out anytime. Have a great day!"
                self.send_message(closing_message)
                self.follow_up_count += 1  # Increment to prevent resending
                self.follow_up_sent = True  # Stop all further follow-ups

    def run(self):
        """Main bot loop"""
        if not self.chatbot.initialize():
            logging.error("Failed to initialize Gemini Chatbot")
            return

        if not self.setup_driver():
            return

        self.driver.get("https://web.whatsapp.com")
        
        if not self.wait_for_login():
            print("Please log in manually and restart.")
            return

        # Ensure chat is open
        if not self.open_chat(self.target_contact):
            print(f"Could not find chat with {self.target_contact}. Please open it manually.")
        
        print(f"\n🤖 Bot is running! Monitoring chat: {self.target_contact}")
        print("⏸️  Bot is INACTIVE. Waiting for /start command from Meet...")
        print("💡 Commands: /start (activate bot) | /stop (deactivate bot)")
        print("Press Ctrl+C to stop.\n")

        # Get the current last message to ignore chat history
        initial_message = self.get_last_incoming_message()
        self.last_processed_message = initial_message  # Mark all old messages as processed
        logging.info(f"Bot started. Ignoring chat history. Will only process new messages.")

        try:
            while True:
                # 1. Get last message
                current_message = self.get_last_incoming_message()
                
                # 2. Check if it's a new message
                if current_message and current_message != self.last_processed_message:
                    logging.info(f"New message received: {current_message}")
                    
                    # Update last message timestamp
                    self.last_user_message_time = time.time()
                    self.follow_up_sent = False  # Reset follow-up flag on new message
                    self.follow_up_count = 0  # Reset follow-up counter
                    
                    # 3. Handle bot commands
                    if current_message.strip() == "/start":
                        self.bot_active = True
                        self.send_message("Bot activated! I'm ready to answer your questions about Mori Park.")
                        logging.info("Bot activated by /start command")
                        self.last_processed_message = current_message
                        continue
                    
                    elif current_message.strip() == "/stop":
                        self.bot_active = False
                        self.send_message("Bot deactivated. Send /start to activate me again.")
                        logging.info("Bot deactivated by /stop command")
                        self.last_processed_message = current_message
                        continue
                    
                    # 4. Only respond if bot is active
                    if not self.bot_active:
                        logging.info("Bot is inactive. Waiting for /start command...")
                        self.last_processed_message = current_message
                        continue
                    
                    # 5. Check if we're in lead collection mode
                    if self.collecting_lead:
                        # Collecting lead information
                        if 'name' not in self.lead_data:
                            # Extract and save name
                            name = self.lead_manager.extract_name(current_message)
                            self.lead_data['name'] = name
                            logging.info(f"Lead collection: Name received - {name}")
                            self.send_message(f"Thank you, {name}! Could you please share your contact number as well?")
                        elif 'number' not in self.lead_data:
                            # Extract and save phone number
                            phone = self.lead_manager.extract_phone(current_message)
                            if self.lead_manager.is_valid_phone(phone):
                                self.lead_data['number'] = phone
                                logging.info(f"Lead collection: Phone received - {phone}")
                                
                                # Save to Excel
                                self.lead_manager.save_lead(
                                    self.lead_data['name'],
                                    phone,
                                    self.pending_question
                                )
                                
                                # Send confirmation
                                self.send_message(f"Perfect! Thank you for your details. Our executive will contact you shortly to discuss your query. Is there anything else I can help you with today?")
                                
                                # Reset lead collection
                                self.collecting_lead = False
                                self.lead_data = {}
                                self.pending_question = ""
                            else:
                                self.send_message("I didn't quite catch that. Could you please share your contact number? (e.g., +60123456789)")
                        
                        self.last_processed_message = current_message
                        continue
                    
                    # 6. Generate response for active bot
                    response = self.chatbot.get_response(current_message)
                    logging.info(f"AI Response: {response}")
                    
                    # 7. Check if response indicates unknown question
                    if "UNKNOWN_QUESTION:" in response:
                        # Start lead collection
                        self.collecting_lead = True
                        self.pending_question = current_message
                        self.lead_data = {}
                        
                        # Extract the message after the marker
                        clean_response = response.replace("UNKNOWN_QUESTION:", "").strip()
                        self.send_message(clean_response)
                        logging.info("Unknown question detected. Starting lead collection...")
                    else:
                        # 8. Send normal response
                        self.send_message(response)
                    
                    # 9. Update state
                    self.last_processed_message = current_message
                
                # 10. Check for user inactivity
                self.check_inactivity()
                
                time.sleep(2)  # Check every 2 seconds
                
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user.")
        except Exception as e:
            logging.error(f"Unexpected error: {e}")
        finally:
            if self.driver:
                self.driver.quit()

if __name__ == "__main__":
    bot = WhatsAppBot()
    bot.run()
