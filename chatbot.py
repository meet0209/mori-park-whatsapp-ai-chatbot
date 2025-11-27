import google.generativeai as genai
import config
from faq_processor import FAQProcessor

class MoriParkChatbot:
    """AI Chatbot for Mori Park using Gemini API"""
    
    def __init__(self):
        self.api_key = config.GEMINI_API_KEY
        self.model_name = config.GEMINI_MODEL
        self.model = None
        self.faq_processor = FAQProcessor()
        self.chat_session = None
        
    def initialize(self):
        """Initialize the chatbot"""
        # Check API key
        if not self.api_key:
            print("❌ ERROR: GEMINI_API_KEY not found!")
            print("Please create a .env file with your Gemini API key")
            print("Get your free API key from: https://aistudio.google.com/app/apikey")
            return False
        
        # Configure Gemini
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel(self.model_name)
            print(f"✅ Gemini API initialized with model: {self.model_name}")
        except Exception as e:
            print(f"❌ Error initializing Gemini: {e}")
            return False
        
        # Load FAQ
        if not self.faq_processor.load_faq():
            return False
        
        # Start chat session with FAQ context
        system_instruction = self.faq_processor.get_faq_context()
        self.chat_session = self.model.start_chat(history=[])
        
        # Send system instruction as first message
        self.chat_session.send_message(f"SYSTEM: {system_instruction}")
        
        print("✅ Chatbot initialized successfully!\n")
        return True
    
    def get_response(self, user_message):
        """Get chatbot response for user message"""
        try:
            # Send message and get response
            response = self.chat_session.send_message(user_message)
            return response.text
            
        except Exception as e:
            print(f"❌ Error getting response: {e}")
            return "Sorry, I encountered an error. Please try again."
    
    def run_console_chat(self):
        """Run chatbot in console mode for testing"""
        print("\n" + "="*60)
        print("🏠 MORI PARK CHATBOT - Console Mode")
        print("="*60)
        print("Ask me anything about Mori Park property!")
        print("Type 'quit' or 'exit' to end the conversation")
        print("="*60 + "\n")
        
        while True:
            # Get user input
            user_input = input("You: ").strip()
            
            # Check for exit
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\n👋 Thank you for chatting! Have a great day!")
                break
            
            # Skip empty input
            if not user_input:
                continue
            
            # Get and display response
            response = self.get_response(user_input)
            print(f"\nBot: {response}\n")


if __name__ == "__main__":
    # Create and run chatbot
    bot = MoriParkChatbot()
    
    if bot.initialize():
        bot.run_console_chat()
    else:
        print("\n❌ Failed to initialize chatbot. Please check your configuration.")
