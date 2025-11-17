#!/usr/bin/env python3
"""
Security Design Principles Finder
A tool to analyze code repositories for security vulnerabilities using local LLMs via Ollama.
"""

import argparse
import os
import sys
from pathlib import Path
from typing import List, Dict, Optional
import json
from datetime import datetime

try:
    import ollama
except ImportError:
    print("Error: ollama package not installed. Run: pip install ollama")
    sys.exit(1)


# Common code and configuration file extensions to analyze
DEFAULT_EXTENSIONS = {
    # Code files
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.c', '.cpp', '.cs', '.go',
    '.rb', '.php', '.swift', '.kt', '.rs', '.scala', '.sh', '.bash',
    # Config files
    '.yml', '.yaml', '.json', '.xml', '.toml', '.ini', '.conf', '.config',
    '.env', '.properties',
    # Web files
    '.html', '.css', '.sql',
    # Docker and CI/CD
    'Dockerfile', '.dockerignore', '.gitlab-ci.yml', '.github'
}

# Files to always skip
SKIP_PATTERNS = {
    '__pycache__', 'node_modules', '.git', '.venv', 'venv', 'env',
    'dist', 'build', '.next', '.nuxt', 'vendor', 'target',
    '.pytest_cache', '.mypy_cache', 'coverage', '.tox'
}

# Default security analysis prompt
DEFAULT_SECURITY_PROMPT = """You are an experienced application security specialist, entrusted with the task of carefully reviewing the following code for potential security vulnerabilities. Your objective is to conduct a comprehensive analysis, identifying any weak points that could be exploited by malicious actors.

Focus on:
- Authentication and authorization issues
- Input validation and injection vulnerabilities (SQL, XSS, Command Injection, etc.)
- Insecure data storage and transmission
- Cryptographic weaknesses
- Session management issues
- Configuration security
- Dependency vulnerabilities
- Access control problems
- Information disclosure
- Error handling and logging issues

Once identified, provide clear and actionable recommendations to mitigate these risks and strengthen the overall security posture of the application. Focus on issues that could compromise the integrity, confidentiality, or availability of the system, and ensure that your suggestions are practical and implementable.

If no significant security issues are found, briefly state that the code appears secure but mention any minor improvements that could be made."""


class SecurityAnalyzer:
    """Main class for analyzing code repositories for security vulnerabilities."""
    
    def __init__(self, model: str, directory: str, extensions: Optional[List[str]] = None,
                 max_file_size: int = 100000, output_file: Optional[str] = None,
                 custom_prompt: Optional[str] = None):
        """
        Initialize the Security Analyzer.
        
        Args:
            model: Name of the Ollama model to use
            directory: Directory to analyze
            extensions: List of file extensions to analyze
            max_file_size: Maximum file size in bytes to analyze
            output_file: Optional output file for results
            custom_prompt: Optional custom security prompt
        """
        self.model = model
        self.directory = Path(directory).expanduser().resolve()
        self.extensions = set(extensions) if extensions else DEFAULT_EXTENSIONS
        self.max_file_size = max_file_size
        self.output_file = output_file
        self.prompt = custom_prompt if custom_prompt else DEFAULT_SECURITY_PROMPT
        self.results = []
        
        # Verify directory exists
        if not self.directory.exists():
            raise ValueError(f"Directory does not exist: {self.directory}")
        
        if not self.directory.is_dir():
            raise ValueError(f"Path is not a directory: {self.directory}")
    
    def should_analyze_file(self, file_path: Path) -> bool:
        """Determine if a file should be analyzed."""
        # Check if any skip pattern is in the path
        for skip in SKIP_PATTERNS:
            if skip in file_path.parts:
                return False
        
        # Check file extension or exact filename match
        if file_path.suffix in self.extensions or file_path.name in self.extensions:
            # Check file size
            try:
                if file_path.stat().st_size > self.max_file_size:
                    print(f"  ⚠️  Skipping {file_path.name} (too large)")
                    return False
                return True
            except OSError:
                return False
        
        return False
    
    def find_files(self) -> List[Path]:
        """Find all files in the directory that should be analyzed."""
        files = []
        print(f"\n🔍 Scanning directory: {self.directory}")
        
        for file_path in self.directory.rglob('*'):
            if file_path.is_file() and self.should_analyze_file(file_path):
                files.append(file_path)
        
        print(f"✓ Found {len(files)} files to analyze\n")
        return sorted(files)
    
    def read_file_content(self, file_path: Path) -> Optional[str]:
        """Read file content, handling encoding issues."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin-1') as f:
                    return f.read()
            except Exception as e:
                print(f"  ⚠️  Could not read {file_path.name}: {e}")
                return None
        except Exception as e:
            print(f"  ⚠️  Error reading {file_path.name}: {e}")
            return None
    
    def analyze_file(self, file_path: Path) -> Dict:
        """Analyze a single file for security vulnerabilities."""
        relative_path = file_path.relative_to(self.directory)
        print(f"📝 Analyzing: {relative_path}")
        
        content = self.read_file_content(file_path)
        if content is None:
            return {
                'file': str(relative_path),
                'status': 'error',
                'message': 'Could not read file'
            }
        
        # Construct the full prompt
        full_prompt = f"{self.prompt}\n\n---\nFile: {relative_path}\n---\n\n{content}"
        
        try:
            # Call Ollama API
            response = ollama.chat(
                model=self.model,
                messages=[
                    {
                        'role': 'user',
                        'content': full_prompt
                    }
                ]
            )
            
            analysis = response['message']['content']
            
            result = {
                'file': str(relative_path),
                'status': 'success',
                'analysis': analysis,
                'timestamp': datetime.now().isoformat()
            }
            
            print(f"✓ Completed: {relative_path}\n")
            return result
            
        except Exception as e:
            print(f"✗ Error analyzing {relative_path}: {e}\n")
            return {
                'file': str(relative_path),
                'status': 'error',
                'message': str(e)
            }
    
    def run_analysis(self):
        """Run the security analysis on all files."""
        print(f"🚀 Starting security analysis with model: {self.model}")
        print(f"📁 Target directory: {self.directory}")
        print("=" * 80)
        
        # Find files to analyze
        files = self.find_files()
        
        if not files:
            print("⚠️  No files found to analyze!")
            return
        
        # Analyze each file
        for i, file_path in enumerate(files, 1):
            print(f"\n[{i}/{len(files)}]")
            result = self.analyze_file(file_path)
            self.results.append(result)
        
        # Display summary
        self.display_summary()
        
        # Save results if output file specified
        if self.output_file:
            self.save_results()
    
    def display_summary(self):
        """Display a summary of the analysis results."""
        print("\n" + "=" * 80)
        print("📊 ANALYSIS SUMMARY")
        print("=" * 80)
        
        successful = sum(1 for r in self.results if r['status'] == 'success')
        failed = sum(1 for r in self.results if r['status'] == 'error')
        
        print(f"\nTotal files analyzed: {len(self.results)}")
        print(f"✓ Successful: {successful}")
        print(f"✗ Failed: {failed}")
        
        print("\n" + "=" * 80)
        print("📋 DETAILED FINDINGS")
        print("=" * 80)
        
        for result in self.results:
            if result['status'] == 'success':
                print(f"\n{'─' * 80}")
                print(f"📄 File: {result['file']}")
                print(f"{'─' * 80}")
                print(result['analysis'])
            else:
                print(f"\n✗ {result['file']}: {result.get('message', 'Unknown error')}")
    
    def save_results(self):
        """Save analysis results to a file."""
        output_path = Path(self.output_file)
        
        # Determine format based on extension
        if output_path.suffix == '.json':
            self.save_json(output_path)
        else:
            self.save_text(output_path)
    
    def save_json(self, output_path: Path):
        """Save results as JSON."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump({
                    'metadata': {
                        'model': self.model,
                        'directory': str(self.directory),
                        'timestamp': datetime.now().isoformat(),
                        'total_files': len(self.results)
                    },
                    'results': self.results
                }, f, indent=2)
            print(f"\n💾 Results saved to: {output_path}")
        except Exception as e:
            print(f"\n✗ Error saving results: {e}")
    
    def save_text(self, output_path: Path):
        """Save results as text."""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(f"Security Analysis Report\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Model: {self.model}\n")
                f.write(f"Directory: {self.directory}\n")
                f.write(f"{'=' * 80}\n\n")
                
                for result in self.results:
                    if result['status'] == 'success':
                        f.write(f"{'─' * 80}\n")
                        f.write(f"File: {result['file']}\n")
                        f.write(f"{'─' * 80}\n")
                        f.write(result['analysis'])
                        f.write("\n\n")
                    else:
                        f.write(f"✗ {result['file']}: {result.get('message', 'Unknown error')}\n\n")
            
            print(f"\n💾 Results saved to: {output_path}")
        except Exception as e:
            print(f"\n✗ Error saving results: {e}")


def verify_ollama_connection(model: str) -> bool:
    """Verify that Ollama is running and the model is available."""
    try:
        # Try to list models
        models_response = ollama.list()
        
        # Handle different response formats
        if isinstance(models_response, dict) and 'models' in models_response:
            models_list = models_response['models']
        else:
            models_list = []
        
        # Extract model names
        available_models = []
        for m in models_list:
            if isinstance(m, dict):
                # Handle both 'name' and 'model' keys
                model_name = m.get('name', m.get('model', ''))
                if model_name:
                    available_models.append(model_name)
        
        # Check if the specified model is available
        model_found = any(model in m for m in available_models)
        
        if not model_found and available_models:
            print(f"⚠️  Warning: Model '{model}' not found in available models.")
            print(f"Available models: {', '.join(available_models)}")
            print(f"\nTo pull the model, run: ollama pull {model}")
            print(f"Continuing anyway...")
            # Note: Model might still work even if not shown in list
        
        return True
    except Exception as e:
        print(f"✗ Error connecting to Ollama: {e}")
        print("\nMake sure Ollama is running. Start it with: ollama serve")
        return False


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(
        description='Analyze code repositories for security vulnerabilities using local LLMs.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --dir=~/Projects/myapp
  %(prog)s --model=granite-code --dir=~/Projects/myapp
  %(prog)s --model=llama2 --dir=/path/to/code --output=report.txt
  %(prog)s --model=codellama --dir=. --extensions .py .js --max-size=50000
        """
    )
    
    parser.add_argument(
        '--model',
        type=str,
        default='qwen2.5-coder:0.5b',
        help='Ollama model to use (default: qwen2.5-coder:0.5b). Other options: granite-code, llama2, codellama'
    )
    
    parser.add_argument(
        '--dir',
        type=str,
        required=True,
        help='Directory to analyze (e.g., ~/Documents/myproject)'
    )
    
    parser.add_argument(
        '--extensions',
        type=str,
        nargs='+',
        help='File extensions to analyze (default: common code/config files)'
    )
    
    parser.add_argument(
        '--max-size',
        type=int,
        default=100000,
        help='Maximum file size in bytes to analyze (default: 100000)'
    )
    
    parser.add_argument(
        '--output',
        type=str,
        help='Output file for results (txt or json)'
    )
    
    parser.add_argument(
        '--prompt',
        type=str,
        help='Path to custom prompt file'
    )
    
    parser.add_argument(
        '--list-extensions',
        action='store_true',
        help='List default file extensions and exit'
    )
    
    args = parser.parse_args()
    
    # Handle --list-extensions flag
    if args.list_extensions:
        print("Default file extensions analyzed:")
        for ext in sorted(DEFAULT_EXTENSIONS):
            print(f"  {ext}")
        sys.exit(0)
    
    # Load custom prompt if provided
    custom_prompt = None
    if args.prompt:
        try:
            with open(args.prompt, 'r', encoding='utf-8') as f:
                custom_prompt = f.read()
            print(f"✓ Loaded custom prompt from: {args.prompt}")
        except Exception as e:
            print(f"✗ Error loading prompt file: {e}")
            sys.exit(1)
    
    # Verify Ollama connection
    if not verify_ollama_connection(args.model):
        sys.exit(1)
    
    try:
        # Create and run analyzer
        analyzer = SecurityAnalyzer(
            model=args.model,
            directory=args.dir,
            extensions=args.extensions,
            max_file_size=args.max_size,
            output_file=args.output,
            custom_prompt=custom_prompt
        )
        
        analyzer.run_analysis()
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

