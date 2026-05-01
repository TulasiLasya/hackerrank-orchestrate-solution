import os
import re
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from crewai import Agent, Task, Crew
from crewai.llm import LLM

load_dotenv('../.env')
api_key = os.getenv("GEMINI_API_KEY")

class FinalSupportAgent:
    def __init__(self):
        print("=" * 60)
        print("Final Support Agent - HackerRank Orchestrate")
        print("=" * 60)
        
        self.llm = LLM(
            model="gemini/gemini-3-flash-preview",
            api_key=api_key,
            temperature=0.3
        )
        print("✅ LLM: Gemini 3 Flash Preview")
        
        self.documents = self.load_documents()
        print(f"✅ Loaded {len(self.documents)} documents")
        
        self.setup_agents()
        print("✅ Agents ready")
        print("=" * 60)
    
    def load_documents(self):
        docs = []
        data_path = Path("../data")
        for product in ['hackerrank', 'claude', 'visa']:
            product_path = data_path / product
            if product_path.exists():
                for file_path in product_path.iterdir():
                    if file_path.is_file():
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                            docs.append({
                                'product': product,
                                'file': file_path.name,
                                'content': content[:3000]
                            })
                        except:
                            pass
        return docs
    
    def setup_agents(self):
        self.router_agent = Agent(
            role="Router",
            goal="Identify product and escalation needs",
            backstory="Route to hackerrank/claude/visa. Escalate for passwords, hacks, stolen info.",
            llm=self.llm,
            verbose=False
        )
        
        self.hr_agent = Agent(
            role="HackerRank Expert",
            goal="Answer from hackerrank docs only",
            backstory="You handle coding tests, candidates, interviews.",
            llm=self.llm,
            verbose=False
        )
        
        self.claude_agent = Agent(
            role="Claude Expert", 
            goal="Answer from claude docs only",
            backstory="You handle API keys, rate limits, models.",
            llm=self.llm,
            verbose=False
        )
        
        self.visa_agent = Agent(
            role="Visa Expert",
            goal="Answer from visa docs only", 
            backstory="You handle payments, cards, disputes.",
            llm=self.llm,
            verbose=False
        )
    
    def get_product_docs(self, product):
        product_docs = [d for d in self.documents if d['product'] == product]
        if product_docs:
            return "\n\n---\n\n".join([d['content'] for d in product_docs[:2]])
        return ""
    
    def clean_text(self, text):
        """Clean text for CSV - remove line breaks and extra spaces"""
        if not text:
            return text
        text = re.sub(r'\n+', ' ', str(text))
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def process_ticket(self, question):
        """Process a single ticket and return output dict with NO ticket_id"""
        
        question_lower = question.lower()
        
        # Escalation check
        escalation_keywords = ['password', 'credential', 'hack', 'breach', 'stolen', 
                               'unauthorized', 'credit card', 'ssn', 'personal information']
        if any(kw in question_lower for kw in escalation_keywords):
            return {
                'status': 'escalated',
                'product_area': 'security',
                'response': self.clean_text("This ticket contains sensitive information and has been escalated to our security team."),
                'justification': self.clean_text("Contains security-related keywords requiring human review"),
                'request_type': 'invalid'
            }
        
        # Product detection
        if any(word in question_lower for word in ['hackerrank', 'coding', 'test', 'candidate', 'interview', 'challenge']):
            product = 'hackerrank'
            specialist = self.hr_agent
        elif any(word in question_lower for word in ['claude', 'anthropic', 'ai', 'model', 'prompt', 'api', 'token']):
            product = 'claude'
            specialist = self.claude_agent
        elif any(word in question_lower for word in ['visa', 'payment', 'transaction', 'card', 'merchant']):
            product = 'visa'
            specialist = self.visa_agent
        else:
            return {
                'status': 'escalated',
                'product_area': 'general',
                'response': self.clean_text("Could not determine which product this relates to. Escalated for manual review."),
                'justification': self.clean_text("Unable to route to specific product area"),
                'request_type': 'product_issue'
            }
        
        # Get docs and search
        docs_content = self.get_product_docs(product)
        
        if not docs_content:
            return {
                'status': 'escalated',
                'product_area': product,
                'response': self.clean_text(f"No documentation available for {product}. Escalated for review."),
                'justification': self.clean_text(f"No documentation found in corpus for {product}"),
                'request_type': 'product_issue'
            }
        
        # Simple keyword search in docs
        question_words = set(re.findall(r'\b\w{4,}\b', question_lower))
        best_match = None
        best_score = 0
        best_sentence = ""
        
        for doc in self.documents:
            if doc['product'] != product:
                continue
            sentences = re.split(r'[.!?]+', doc['content'])
            for sentence in sentences:
                if len(sentence) < 30:
                    continue
                sentence_lower = sentence.lower()
                score = sum(1 for w in question_words if w in sentence_lower)
                if score > best_score:
                    best_score = score
                    best_sentence = sentence.strip()
                    best_match = doc
        
        if best_match and best_score > 0:
            response = f"{best_sentence}. (Source: {best_match['product']} - {best_match['file']})"
            request_type = 'product_issue'
            if any(w in question_lower for w in ['bug', 'error', 'crash']):
                request_type = 'bug'
            elif any(w in question_lower for w in ['suggest', 'add', 'improve']):
                request_type = 'feature_request'
            
            return {
                'status': 'replied',
                'product_area': product,
                'response': self.clean_text(response),
                'justification': self.clean_text(f"Found answer in {best_match['product']} documentation - {best_match['file']}"),
                'request_type': request_type
            }
        else:
            return {
                'status': 'escalated',
                'product_area': product,
                'response': self.clean_text(f"I searched the {product} documentation but couldn't find a specific answer. Escalated for review."),
                'justification': self.clean_text(f"No relevant match found in {product} documentation"),
                'request_type': 'product_issue'
            }
    
    def process_csv(self, input_path, output_path):
        """Process all tickets and save in correct format (NO ticket_id)"""
        
        print(f"\n📂 Loading tickets from {input_path}")
        df = pd.read_csv(input_path)
        print(f"📊 Found {len(df)} tickets")
        
        results = []
        for idx, row in df.iterrows():
            # Find the question column (could be 'question', 'Issue', 'Subject', etc.)
            question_col = None
            for col in ['question', 'Issue', 'Subject', 'Description']:
                if col in df.columns:
                    question_col = col
                    break
            
            if not question_col:
                question_col = df.columns[0]  # Use first column
            
            question = str(row[question_col]) if pd.notna(row[question_col]) else ""
            
            if question and question != 'nan':
                print(f"   Processing ticket {idx+1}/{len(df)}...", end='\r')
                result = self.process_ticket(question)
                results.append(result)
        
        # Create DataFrame with CORRECT columns (NO ticket_id)
        output_df = pd.DataFrame(results)
        
        # Ensure columns are in correct order
        correct_order = ['status', 'product_area', 'response', 'justification', 'request_type']
        output_df = output_df[correct_order]
        
        # Save with quoting to handle commas in responses
        output_df.to_csv(output_path, index=False, quoting=1)
        
        print(f"\n\n✅ Results saved to {output_path}")
        print(f"📊 Total tickets processed: {len(results)}")
        print(f"   Replied: {(output_df['status'] == 'replied').sum()}")
        print(f"   Escalated: {(output_df['status'] == 'escalated').sum()}")
        
        return output_df


def main():
    agent = FinalSupportAgent()
    agent.process_csv(
        "../support_tickets/support_tickets.csv",
        "../support_tickets/output.csv"
    )


if __name__ == "__main__":
    main()
