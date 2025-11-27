import pandas as pd
import config

class FAQProcessor:
    """Processes and manages the Mori Park FAQ dataset"""
    
    def __init__(self, faq_file_path=None):
        self.faq_file_path = faq_file_path or config.FAQ_FILE_PATH
        self.faq_data = None
        self.faq_text = ""
        
    def load_faq(self):
        """Load FAQ from Excel file"""
        try:
            # Read the Excel file
            df = pd.read_excel(self.faq_file_path)
            self.faq_data = df
            
            # Convert to text format for Gemini
            self.faq_text = self._convert_to_text()
            
            print(f"✅ Loaded {len(df)} FAQ entries from {self.faq_file_path}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading FAQ: {e}")
            return False
    
    def _convert_to_text(self):
        """Convert FAQ dataframe to readable text format"""
        faq_entries = []
        
        # Assuming the Excel has columns for questions and answers
        # Adjust based on actual column names
        for idx, row in self.faq_data.iterrows():
            # Get all non-null values from the row
            values = [str(val) for val in row.values if pd.notna(val)]
            
            if len(values) >= 2:
                # First value is question, second is answer
                question = values[0]
                answer = values[1]
                faq_entries.append(f"Q: {question}\nA: {answer}\n")
        
        return "\n".join(faq_entries)
    
    def get_faq_context(self):
        """Get FAQ context for Gemini prompt"""
        return f"""You are a helpful real estate assistant for Mori Park, a property development by OSK Developer.

Here is the complete FAQ knowledge base about Mori Park:

{self.faq_text}

Instructions:
- Answer questions based on the FAQ information provided above
- Be friendly, professional, and helpful
- Keep responses concise but informative
- Use emojis occasionally to be friendly (but remember they might be stripped)

IMPORTANT - Unknown Questions:
- If a user asks something that is NOT covered in the FAQ above (like "When are you starting the new site?" or other questions not in the FAQ), respond with EXACTLY this text:
"UNKNOWN_QUESTION: I don't have that specific information in my knowledge base. Our executive team would be happy to help you with this. Please share your name and contact number so we can have someone reach out to you directly."

- ONLY use this response when the question is truly not in the FAQ
- If the question is related to something in the FAQ, answer it normally from the FAQ
"""
    
    def get_sample_questions(self):
        """Get some sample questions for testing"""
        if self.faq_data is None:
            return []
        
        # Extract first column as questions (adjust based on actual structure)
        questions = []
        for idx, row in self.faq_data.head(10).iterrows():
            values = [str(val) for val in row.values if pd.notna(val)]
            if values:
                questions.append(values[0])
        
        return questions


if __name__ == "__main__":
    # Test the FAQ processor
    processor = FAQProcessor()
    if processor.load_faq():
        print("\n" + "="*50)
        print("FAQ CONTEXT FOR GEMINI:")
        print("="*50)
        print(processor.get_faq_context()[:500] + "...")
        
        print("\n" + "="*50)
        print("SAMPLE QUESTIONS:")
        print("="*50)
        for i, q in enumerate(processor.get_sample_questions(), 1):
            print(f"{i}. {q}")
