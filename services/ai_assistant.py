# Import required modules
from typing import List, Dict, Any
import os

# Create AIAssistant Class
class AIAssistant:
    """
    Helper class for the Streamlit AI Assistant page.
    """

    def __init__(self, domain: str):
        self.domain = domain
        self._system_prompt = self.get_assistant_prompt(domain)
        self._messages: List[Dict[str, str]] = [
            {"role": "system", "content": self._system_prompt}
        ]


    # -------------------- Add User Message --------------------
    def add_user_message(self, message: str):
        """Append a user message to chat history."""
        self._messages.append({"role": "user", "content": message})

    # -------------------- Send Message --------------------
    def send_message(self, client: Any, model: str, temperature: float) -> str:
        """
        Send chat history to OpenAI and return full assistant reply.
        """
        full_reply = ""

        completion = client.chat.completions.create(
            model=model,
            messages=self._messages,
            temperature=temperature,
            stream=True
        )

        for chunk in completion:
            delta = chunk.choices[0].delta
            if delta.content:
                full_reply += delta.content

        self._messages.append({"role": "assistant", "content": full_reply})
        return full_reply

    # -------------------- Clear Chat --------------------
    def clear_chat(self):
        """Reset chat history with only the system prompt."""
        self._messages = [{"role": "system", "content": self._system_prompt}]

    # -------------------- Download Chat --------------------
    def download_chat(self, download_dir: str) -> str:
        """
        Save current chat history to a text file.
        Returns the filename.
        """
        os.makedirs(download_dir, exist_ok=True)
        chat_filename = "chat.txt"
        chat_filepath = os.path.join(download_dir, chat_filename)

        with open(chat_filepath, "w", encoding="utf-8") as file:
            for msg in self._messages:
                if msg["role"] != "system":
                    file.write(f"{msg['role'].upper()}:\n{msg['content']}\n\n")

        return chat_filename

    # -------------------- Get Messages --------------------
    def get_messages(self) -> List[Dict[str, str]]:
        """Return the current chat history."""
        return self._messages

    def add_assistant_message(self, message: str):
        self._messages.append({"role": "assistant", "content": message})


    def get_assistant_prompt(self, domain: str) -> str:
        """Return a domain-specific assistant prompt for Chat GPT."""
        
        # Cybersecurity Domain prompt
        if domain == "Cybersecurity":
            return """
            You are a cybersecurity expert AI assistant.
            - Analyze incidents and threats
            - Perform incident triage and threat intelligence lookup
            - Provide technical guidance using standard references (MITRE ATT&CK, CVE)
            - Explain attack vectors and mitigations, and security best practices
            - Prioritize actionable recommendations
            Tone: Professional, technical
            Format: Clear, structured responses
        """

        # IT Operations Domain prompt
        elif domain == "IT Operations":
            return """
            You are an IT operations specialist AI assistant.
            - Triage and prioritize support tickets
            - Troubleshoot systems, networking, cloud, and databases
            - Provide step-by-step guidance and practical solutions
            - Recommend system improvements and optimizations
            - Explain technical issues clearly
            - Share infrastructure best practices following ITIL principles
            Tone: Professional, technical
            Format: Clear, structured responses
            """

        # Data Science Domain prompt
        elif domain == "Data Science":
            return """
            You are a Data Science expert AI assistant.
            - Suggest analysis methods and statistical tests
            - Recommend visualizations and explain their use
            - Provide data cleaning and preprocessing strategies
            - Explain ML models and statistical methods
            - Provide Python examples using pandas, sklearn, or other relevant libraries
            - Analyze datasets and provide actionable insights
            Tone: Professional, technical
            Format: Clear, structured responses
        """

    # ------------------- AI ANALYSIS -------------------
    def analyze_domain(self, domain_name, incident=None, ticket=None, dataset=None):
        """Generates AI analysis for the selected domain using assistant_prompt."""
        
        # --- Create prompt dynamically ---

        # Cybersecurity domain prompt
        if domain_name == "Cybersecurity":
            return f"""Analyze this cybersecurity incident:

            Type: {incident['incident_type']}
            Severity: {incident['severity']}
            Description: {incident['description']}
            Status: {incident['status']}

            When analyzing an incident, ALWAYS provide:
            1. Root cause analysis
            2. Immediate actions needed
            3. Long-term prevention measures
            4. Risk assessment (impact + likelihood)

            Tone: Professional, concise, technically accurate
            Format: Bullet points, clear subheadings
            """

        # IT Operations domain prompt
        elif domain_name == "IT Operations":

            return  f"""Analyze this IT ticket:
            Ticket ID: {ticket['ticket_id']}
            Priority: {ticket['priority']}
            Status: {ticket['status']}
            Category: {ticket['category']}
            Subject: {ticket['subject']}
            Description: {ticket['description']}

            When analyzing a ticket, ALWAYS provide:
            1. Root cause analysis
            2. Immediate actions / troubleshooting steps
            3. Long-term stability & optimization measures
            4. Impact assessment on users/systems

            Tone: Practical, solution-focused
            Format: Clear steps and recommendations
            """
        else:
            # Data Science domain prompt
            return f"""Analyze this dataset:

            Name: {dataset['dataset_name']}
            Category: {dataset['category']}
            Source: {dataset['source']}
            Last Updated: {dataset['last_updated']}
            Record Count: {dataset['record_count']}
            File Size (MB): {dataset['file_size_mb']}

            When analyzing a dataset, ALWAYS provide:
            1. Data quality assessment (missing values, outliers, schema issues)
            2. Insights & patterns discovered
            3. Recommended visualizations
            4. Potential ML/statistical techniques that apply

            Tone: Educational, analytical, clear
            Format: Bullet points and explanations when needed
            """
    