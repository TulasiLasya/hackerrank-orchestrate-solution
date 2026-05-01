# Support Ticket Agent - HackerRank Orchestrate

A terminal-based AI agent that triages support tickets across HackerRank, Claude, and Visa ecosystems using only the provided support corpus.

## Requirements

- Python 3.10 or higher  
- Gemini API key (free from Google AI Studio)

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Set Up API Key

Get your free API key from Google AI Studio

Create a `.env` file in the project root (parent folder of `code/`):

```bash
echo "GEMINI_API_KEY=your_api_key_here" > ../.env
```

## Running the Agent

From the `code/` directory:

```bash
python final_agent.py
```

The agent will:

- Load documents from `../data/` folder  
- Process tickets from `../support_tickets/support_tickets.csv`  
- Save predictions to `../support_tickets/output.csv`  

## Output Format

The agent generates a CSV file with exactly 5 columns:

| Column         | Allowed Values                                      |
|---------------|-----------------------------------------------------|
| status        | replied, escalated                                  |
| product_area  | hackerrank, claude, visa, security, general         |
| response      | User-facing answer grounded in the corpus            |
| justification | Explanation of the decision                         |
| request_type  | product_issue, feature_request, bug, invalid        |

## Architecture

The agent uses a multi-agent approach with CrewAI framework:

- **Security Check** – Escalates tickets with sensitive keywords  
- **Router Agent** – Identifies which product the ticket relates to  
- **Product Specialists** – Each product has a dedicated agent  
- **Response Generator** – Creates grounded responses with source citations  

## How It Works

1. Read ticket from CSV  
2. Check for security keywords (password, hack, stolen, etc.)  
3. If found → Escalate  
4. Identify product (HackerRank, Claude, or Visa)  
5. If unknown → Escalate  
6. Search only the identified product's documentation  
7. If relevant doc found → Reply with citation  
8. If no doc found → Escalate  
9. Write output to CSV  

## Dependencies

- crewai  
- crewai-tools  
- google-generativeai  
- pandas  
- python-dotenv  

## File Structure

```
hackerrank-orchestrate-may26/
├── code/
│   ├── final_agent.py
│   ├── requirements.txt
│   └── README.md
├── data/
│   ├── hackerrank/
│   ├── claude/
│   └── visa/
├── support_tickets/
│   ├── support_tickets.csv
│   └── output.csv
└── .env
```

## Troubleshooting

### Error: No module named 'crewai'

```bash
pip install -r requirements.txt
```

### Error: API key not found

```bash
# Check if .env exists in project root
ls -la ../.env
```

### Error: No documents loaded

```bash
# Check if data folder exists
ls -la ../data/
```

## Notes

- The agent uses ONLY the provided corpus in `../data/` folder  
- No external API calls for ground-truth answers  
- High-risk or sensitive tickets are always escalated  
- All responses include source citations to prevent hallucinations  

---

## How to Create the File

Run this command to create the README:

```bash
cd ~/hackerrank-orchestrate-may26/code

cat > README.md << 'EOF'
[PASTE THE ENTIRE MARKDOWN ABOVE HERE]
# Support Ticket Agent - HackerRank Orchestrate

A terminal-based AI agent that triages support tickets across HackerRank, Claude, and Visa ecosystems using only the provided support corpus.

## Requirements

- Python 3.10 or higher
- Gemini API key (free from Google AI Studio)

## Installation

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
