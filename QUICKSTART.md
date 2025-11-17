# Quick Start Guide

Get started with the Security Design Principles Finder in 5 minutes!

## Step 1: Install Ollama

If you haven't already, install Ollama:

```bash
# Linux
curl -fsSL https://ollama.ai/install.sh | sh

# macOS
brew install ollama

# Or download from https://ollama.ai
```

## Step 2: Start Ollama Service

```bash
ollama serve
```

Leave this running in the background.

## Step 3: Pull a Model

In a new terminal, pull a code analysis model:

```bash
# Recommended for code analysis
ollama pull granite-code

# Alternative options
ollama pull codellama
ollama pull llama2
ollama pull deepseek-coder
```

## Step 4: Install Python Dependencies

```bash
cd /home/owatkins/Projects/secure_design_principals_finder
pip install -r requirements.txt
```

Or if you prefer using a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 5: Test with Example Code

Run the analyzer on the included vulnerable example code:

```bash
python app.py --model=granite-code --dir=./example_code
```

You should see output like:

```
🚀 Starting security analysis with model: granite-code
📁 Target directory: /home/owatkins/Projects/secure_design_principals_finder/example_code
================================================================================

🔍 Scanning directory: /home/owatkins/Projects/secure_design_principals_finder/example_code
✓ Found 3 files to analyze

[1/3]
📝 Analyzing: auth.js
✓ Completed: auth.js
...
```

## Step 6: Analyze Your Own Code

Now analyze your own project:

```bash
python app.py --model=granite-code --dir="~/Documents/your-project"
```

## Step 7: Save Results

Save the analysis to a file:

```bash
# Save as text
python app.py --model=granite-code --dir="~/Documents/your-project" --output=security_report.txt

# Save as JSON
python app.py --model=granite-code --dir="~/Documents/your-project" --output=security_report.json
```

## Common Commands

### Analyze specific file types only
```bash
python app.py --model=granite-code --dir=./src --extensions .py .js
```

### Adjust maximum file size
```bash
python app.py --model=granite-code --dir=./src --max-size=50000
```

### Use a custom prompt
```bash
python app.py --model=granite-code --dir=./src --prompt=example_prompt.txt
```

### List default file extensions
```bash
python app.py --list-extensions
```

## Available Models for Code Analysis

| Model | Size | Speed | Quality | Best For |
|-------|------|-------|---------|----------|
| `granite-code:3b` | Small | Fast | Good | Quick scans |
| `granite-code:8b` | Medium | Medium | Very Good | Balanced |
| `granite-code:20b` | Large | Slow | Excellent | Thorough analysis |
| `codellama` | Medium | Medium | Very Good | General code |
| `deepseek-coder` | Medium | Medium | Very Good | Security focus |
| `llama2` | Medium | Medium | Good | General purpose |

Pull models with: `ollama pull <model-name>`

## Troubleshooting

### "Error connecting to Ollama"
```bash
# Check if Ollama is running
ps aux | grep ollama

# Start Ollama
ollama serve
```

### "Model not found"
```bash
# List available models
ollama list

# Pull the model
ollama pull granite-code
```

### Analysis is too slow
- Use a smaller model (e.g., `granite-code:3b`)
- Analyze smaller directories
- Filter specific file types with `--extensions`
- Reduce `--max-size`

### Out of memory
- Use a smaller model
- Close other applications
- Analyze directories in smaller chunks

## Next Steps

- Customize `example_prompt.txt` for your specific needs
- Set up automated security scans in your CI/CD pipeline
- Integrate with your code review process
- Create custom prompts for different types of analysis (OWASP Top 10, PCI-DSS, etc.)

## Tips for Best Results

1. **Start with small directories** - Test on a single module before analyzing entire projects
2. **Use code-specific models** - `granite-code` and `codellama` understand code better than general models
3. **Review AI findings** - Always validate recommendations with your security knowledge
4. **Iterate on prompts** - Customize prompts for your specific security requirements
5. **Regular scans** - Make security analysis part of your regular development workflow

---

Happy secure coding! 🔒

