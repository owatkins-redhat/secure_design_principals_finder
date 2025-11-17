# Security Design Principles Finder

A Python application, developed with the assistance of AI, that analyzes code repositories for security vulnerabilities using local Large Language Models (LLMs) via Ollama.

## Features

- 🔍 **Automated Security Analysis**: Scans code files for security vulnerabilities
- 🏠 **100% Local**: Uses Ollama for complete privacy - no data sent to external APIs
- 🎯 **Smart File Detection**: Automatically identifies code and configuration files
- 📊 **Detailed Reports**: Generates comprehensive security analysis reports
- 🔧 **Customizable**: Support for custom prompts and file filters
- 💾 **Multiple Output Formats**: Save results as text or JSON

## Prerequisites

1. **Ollama**: Install Ollama on your system
   - Linux: `curl -fsSL https://ollama.ai/install.sh | sh`
   - macOS/Windows: Download from [ollama.ai](https://ollama.ai)

2. **Python 3.7+**: Ensure Python is installed

3. **Ollama Model**: Pull a code-capable model, for example:
   ```bash
   ollama pull granite-code
   # or
   ollama pull codellama
   # or
   ollama pull llama2
   ```

## Installation

1. Clone or navigate to this directory:
   ```bash
   cd /home/owatkins/Projects/secure_design_principals_finder
   ```

2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Make the script executable (optional):
   ```bash
   chmod +x app.py
   ```

## Usage

### Basic Usage

Analyze a directory with a specific model:

```bash
python app.py --model=granite-code --dir="~/Documents/myproject"
```

### Advanced Usage

**Analyze with custom output file:**
```bash
python app.py --model=granite-code --dir="~/Documents/myproject" --output=security_report.txt
```

**Save results as JSON:**
```bash
python app.py --model=codellama --dir=./src --output=report.json
```

**Specify custom file extensions:**
```bash
python app.py --model=llama2 --dir=. --extensions .py .js .ts .yml
```

**Adjust maximum file size (in bytes):**
```bash
python app.py --model=granite-code --dir=. --max-size=50000
```

**Use a custom security prompt:**
```bash
python app.py --model=granite-code --dir=. --prompt=custom_prompt.txt
```

**List default file extensions:**
```bash
python app.py --list-extensions
```

### Command-Line Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `--model` | Yes | Ollama model name (e.g., `granite-code`, `llama2`, `codellama`) |
| `--dir` | Yes | Directory to analyze (supports `~` expansion) |
| `--extensions` | No | Space-separated list of file extensions to analyze |
| `--max-size` | No | Maximum file size in bytes (default: 100000) |
| `--output` | No | Output file path (.txt or .json) |
| `--prompt` | No | Path to custom prompt file |
| `--list-extensions` | No | Show default file extensions and exit |

## Default File Types Analyzed

The tool automatically analyzes these file types:

**Code Files:**
- Python (.py)
- JavaScript/TypeScript (.js, .ts, .jsx, .tsx)
- Java (.java)
- C/C++ (.c, .cpp)
- C# (.cs)
- Go (.go)
- Ruby (.rb)
- PHP (.php)
- Swift (.swift)
- Kotlin (.kt)
- Rust (.rs)
- Scala (.scala)
- Shell scripts (.sh, .bash)

**Configuration Files:**
- YAML (.yml, .yaml)
- JSON (.json)
- XML (.xml)
- TOML (.toml)
- INI (.ini, .conf, .config)
- Environment (.env)
- Properties (.properties)

**Other:**
- HTML/CSS (.html, .css)
- SQL (.sql)
- Dockerfile
- CI/CD configs

## Skipped Directories

The following directories are automatically skipped:
- `node_modules`, `__pycache__`, `.git`, `.venv`, `venv`, `env`
- `dist`, `build`, `.next`, `.nuxt`, `vendor`, `target`
- `.pytest_cache`, `.mypy_cache`, `coverage`, `.tox`

## Security Analysis Focus

The tool analyzes code for:

- ✅ Authentication and authorization issues
- ✅ Input validation and injection vulnerabilities (SQL, XSS, Command Injection)
- ✅ Insecure data storage and transmission
- ✅ Cryptographic weaknesses
- ✅ Session management issues
- ✅ Configuration security
- ✅ Dependency vulnerabilities
- ✅ Access control problems
- ✅ Information disclosure
- ✅ Error handling and logging issues

## Custom Prompts

You can create a custom prompt file to focus on specific security concerns:

1. Create a text file with your prompt:
   ```bash
   echo "Analyze this code for OWASP Top 10 vulnerabilities..." > my_prompt.txt
   ```

2. Use it with the `--prompt` flag:
   ```bash
   python app.py --model=granite-code --dir=./src --prompt=my_prompt.txt
   ```

## Example Output

```
🚀 Starting security analysis with model: granite-code
📁 Target directory: /home/user/projects/myapp
================================================================================

🔍 Scanning directory: /home/user/projects/myapp
✓ Found 15 files to analyze

[1/15]
📝 Analyzing: src/auth.py
✓ Completed: src/auth.py

[2/15]
📝 Analyzing: config/database.yml
✓ Completed: config/database.yml

...

================================================================================
📊 ANALYSIS SUMMARY
================================================================================

Total files analyzed: 15
✓ Successful: 15
✗ Failed: 0

================================================================================
📋 DETAILED FINDINGS
================================================================================

────────────────────────────────────────────────────────────────────────────────
📄 File: src/auth.py
────────────────────────────────────────────────────────────────────────────────
[Security analysis results here...]
```

## Tips for Best Results

1. **Choose the right model**: Code-specific models like `granite-code` or `codellama` often perform better for code analysis than general models.

2. **Start small**: Test on a single directory first before analyzing large codebases.

3. **Review results**: LLMs can sometimes produce false positives - always review findings with your security knowledge.

4. **Iterate prompts**: Customize prompts for your specific security requirements.

5. **Model performance**: Larger models generally provide better analysis but take longer. Balance quality with speed.

## Troubleshooting

### "Error connecting to Ollama"
- Make sure Ollama is running: `ollama serve`
- Check Ollama is installed: `ollama --version`

### "Model not found"
- Pull the model first: `ollama pull <model-name>`
- List available models: `ollama list`

### "Directory does not exist"
- Check the path is correct
- Use absolute paths or proper `~` expansion
- Ensure you have read permissions

### Analysis is slow
- Reduce file count with `--extensions`
- Lower `--max-size` to skip large files
- Use a smaller/faster model
- Consider analyzing smaller directories

## License

This tool is provided as-is for security analysis purposes. Always review and validate findings before taking action on security recommendations.

## Contributing

Feel free to extend this tool with additional features:
- Support for more file types
- Integration with other LLM providers
- Enhanced reporting capabilities
- Parallel file processing
- Web interface

---

**Note**: This tool uses AI to identify potential security issues. Always perform manual code review and testing in addition to automated analysis.

