import anthropic
import PyPDF2
import io
import os
import streamlit as st

class BlueprintAnalyzer:
    def __init__(self):
        # You'll need to set your API key here
        try:
            api_key = st.secrets["ANTHROPIC_API_KEY"]
        except (KeyError, FileNotFoundError):
            api_key = os.getenv("ANTHROPIC_API_KEY")
        
        if not api_key:
            st.error("API key not configured. Please set ANTHROPIC_API_KEY in secrets.")
            st.stop()
            
        self.client = anthropic.Anthropic(api_key=api_key)
    
    def test_api_connection(self):
        try:
            message = self.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=10,
                messages=[{"role": "user", "content": "Hello"}]
            )
            return f"API working: {message.content[0].text}"
        except Exception as e:
            return f"API Error: {str(e)}"
    
    def extract_text(self, file):
        if file.type == "application/pdf":
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        else:  # text file
            return str(file.read(), "utf-8")
    
    def analyze_current_state(self, content):
        prompt = f"""
        Analyze this Dubai Government service blueprint and extract:
        1. Key touchpoints and service steps
        2. Current pain points and bottlenecks
        3. Stakeholders involved (citizens, staff, systems)
        4. Process flow and handoffs
        
        Content: {content[:2000]}
        
        Format your response with clear sections and be specific about Dubai Government context.
        """
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    
    def generate_improvements(self, current_analysis):
        prompt = f"""
        Based on this Dubai Government service analysis, generate specific improvements:
        
        {current_analysis}
        
        Focus on:
        - Digital transformation opportunities
        - Process automation using AI
        - Citizen experience enhancement
        - Multi-channel integration
        - Arabic language support
        - Integration with Dubai Government digital platforms
        
        Provide specific, actionable recommendations that align with Policy 360.
        """
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        return message.content[0].text
    
    def create_current_journey_diagram(self, analysis):
        prompt = f"""
        Create a Mermaid journey diagram for this service analysis. Return ONLY the mermaid code without any markdown formatting or explanations.

        {analysis[:1000]}

        Format exactly like this example:
        journey
            title Current Passport Renewal Journey
            section Application
              Check Requirements: 2: Citizen
              Gather Documents: 2: Citizen
              Visit Office: 1: Citizen
            section Submission
              Queue and Wait: 1: Citizen
              Submit Documents: 2: Staff
              Make Payment: 3: Citizen
            section Processing
              Document Review: 2: Officer
              Security Check: 3: System
            section Collection
              Receive Notification: 3: System
              Collect Passport: 4: Citizen

        Use scores 1-5. Keep section and step names short (under 20 characters).
        Return ONLY the mermaid code, no explanations.
        """
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Clean the response to remove markdown formatting
        result = message.content[0].text.strip()
        
        # Remove markdown code blocks if present
        if result.startswith('```mermaid'):
            result = result[10:]  # Remove ```mermaid
        if result.startswith('```'):
            result = result[3:]   # Remove ```
        if result.endswith('```'):
            result = result[:-3]  # Remove trailing ```
        
        return result.strip()
    
    def create_future_journey_diagram(self, improvements):
        prompt = f"""
        Create an improved Mermaid journey diagram. Return ONLY the mermaid code without markdown formatting.

        Improvements: {improvements[:1000]}

        Show digital improvements, automation, and better scores (3-5).
        Format exactly like:
        journey
            title Improved Passport Renewal Journey
            section Digital Application
              Online Form: 4: Citizen
              Auto Document Check: 4: System
            section Smart Processing
              AI Verification: 5: System
              Real-time Updates: 4: System
            section Delivery
              SMS Notification: 5: System
              Home Delivery: 5: Courier

        Keep names short and scores high to show improvement.
        Return ONLY the mermaid code, no explanations.
        """
        
        message = self.client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )
        
        # Clean the response to remove markdown formatting
        result = message.content[0].text.strip()
        
        # Remove markdown code blocks if present
        if result.startswith('```mermaid'):
            result = result[10:]
        if result.startswith('```'):
            result = result[3:]
        if result.endswith('```'):
            result = result[:-3]
        
        return result.strip()
    
    def generate_improvement_option(self, current_analysis, focus_type):
      focus_prompts = {
          "efficiency-focused": "Focus on process automation, reducing steps, eliminating bottlenecks, and streamlining workflows.",
          "citizen-experience-focused": "Focus on improving citizen touchpoints, reducing wait times, enhancing communication, and simplifying interactions.",
          "digital-transformation-focused": "Focus on digital-first approaches, AI integration, omnichannel experiences, and paperless processes."
      }
      
      prompt = f"""
      Based on this Dubai Government service analysis, generate specific improvements with a {focus_type} approach:
      
      {current_analysis}
      
      {focus_prompts[focus_type]}
      
      Also consider:
      - Arabic language support
      - Integration with Dubai Government digital platforms
      - Policy 360 alignment
      
      Provide specific, actionable recommendations.
      """
      
      message = self.client.messages.create(
          model="claude-sonnet-4-20250514",
          max_tokens=800,
          messages=[{"role": "user", "content": prompt}]
      )
      return message.content[0].text

    def evaluate_best_option(self, option1, option2, option3):
      prompt = f"""
      Evaluate these three service improvement options and determine which is best for Dubai Government:
      
      Option 1 (Efficiency): {option1[:500]}
      Option 2 (Citizen Experience): {option2[:500]}
      Option 3 (Digital Transformation): {option3[:500]}
      
      Consider: impact, feasibility, alignment with Policy 360, and ROI.
      Return only the number (1, 2, or 3) of the best option.
      """
      
      message = self.client.messages.create(
          model="claude-sonnet-4-20250514",
          max_tokens=50,
          messages=[{"role": "user", "content": prompt}]
      )
      return message.content[0].text.strip()
        