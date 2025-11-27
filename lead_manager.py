import openpyxl
from openpyxl import Workbook
import os
from datetime import datetime
import re

class LeadManager:
    """Manages lead collection and Excel storage"""
    
    def __init__(self, excel_file="leads.xlsx"):
        self.excel_file = excel_file
        self.ensure_excel_exists()
    
    def ensure_excel_exists(self):
        """Create Excel file with headers if it doesn't exist"""
        if not os.path.exists(self.excel_file):
            wb = Workbook()
            ws = wb.active
            ws.title = "Leads"
            
            # Headers
            ws['A1'] = "Timestamp"
            ws['B1'] = "Name"
            ws['C1'] = "Contact Number"
            ws['D1'] = "Question Asked"
            
            wb.save(self.excel_file)
            print(f"Created new leads file: {self.excel_file}")
    
    def save_lead(self, name, contact_number, question):
        """Save a lead to the Excel file"""
        try:
            wb = openpyxl.load_workbook(self.excel_file)
            ws = wb.active
            
            # Find next empty row
            next_row = ws.max_row + 1
            
            # Add data
            ws[f'A{next_row}'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ws[f'B{next_row}'] = name
            ws[f'C{next_row}'] = contact_number
            ws[f'D{next_row}'] = question
            
            wb.save(self.excel_file)
            print(f"Lead saved: {name}, {contact_number}")
            return True
            
        except Exception as e:
            print(f"Error saving lead: {e}")
            return False
    
    @staticmethod
    def extract_name(text):
        """Extract name from user message"""
        # Remove common phrases
        text = text.lower()
        text = re.sub(r'(my name is|i am|i\'m|name:|this is)\s*', '', text, flags=re.IGNORECASE)
        text = text.strip()
        
        # Capitalize words
        name = ' '.join(word.capitalize() for word in text.split())
        return name if name else text
    
    @staticmethod
    def extract_phone(text):
        """Extract phone number from user message"""
        # Remove common phrases
        text = text.lower()
        text = re.sub(r'(my number is|contact|phone|number:?)\s*', '', text, flags=re.IGNORECASE)
        
        # Extract digits and common phone formats
        phone = re.sub(r'[^\d+\-\(\)\s]', '', text)
        phone = phone.strip()
        
        return phone if phone else text
    
    @staticmethod
    def is_valid_phone(phone):
        """Check if phone number looks valid (at least 8 digits)"""
        digits = re.sub(r'\D', '', phone)
        return len(digits) >= 8


if __name__ == "__main__":
    # Test the lead manager
    manager = LeadManager("leads.xlsx")
    manager.save_lead("John Doe", "+60123456789", "When are you starting the new site?")
    print("Test lead saved successfully!")
