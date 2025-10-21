# Quick Start Guide

Get up and running with the Ollama Configuration Test Harness in minutes!

## Prerequisites

1. **Python 3.7+** installed on your system
2. **Ollama** running (default: `http://localhost:11434`)
3. At least one Ollama model installed (e.g., `ollama pull llama2`)

## Step-by-Step Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs the only required dependency: `requests`

### 2. Verify Ollama is Running

Check that Ollama is accessible:

**Windows:**
```cmd
curl http://localhost:11434/api/version
```

**Linux/Mac:**
```bash
curl http://localhost:11434/api/version
```

You should see a JSON response with the version number.

### 3. Configure Ollama for Testing (CRITICAL!)

⚠️ **IMPORTANT:** Before running tests, configure `OLLAMA_NUM_PARALLEL` to avoid timeout issues!

**Windows (PowerShell as Administrator):**
```powershell
[System.Environment]::SetEnvironmentVariable('OLLAMA_NUM_PARALLEL', '4', 'Machine')
```

**Linux/Mac:**
```bash
export OLLAMA_NUM_PARALLEL=4
echo 'export OLLAMA_NUM_PARALLEL=4' >> ~/.bashrc
source ~/.bashrc
```

**Restart Ollama:**
```bash
# Windows: Close Ollama from system tray, then restart from Start menu

# Linux/Mac:
pkill ollama
ollama serve
```

**Why?** The default value (`1`) processes only one request at a time, causing timeouts with parallel testing.

### 4. Run Your First Test

Choose one of these methods:

#### Option A: Quick Test (Recommended for First Run)

**Windows:**
```cmd
run_test.bat
```

**Linux/Mac:**
```bash
chmod +x run_test.sh
./run_test.sh
```

This runs the behavioral test which:
- Connects to your Ollama instance
- Tests parallel request handling
- Attempts to determine configuration values
- Provides estimated values for `OLLAMA_NUM_PARALLEL` and `OLLAMA_MAX_LOADED_MODELS`

#### Option B: Python Direct Execution

```bash
python ollama_config_tester.py
```

#### Option C: Configuration-Based Testing

1. Create your config file:
```bash
cp config.json.example config.json
```

2. Edit `config.json` with your Ollama server details

3. Run the test:
```bash
python run_with_config.py
```

## Understanding the Results

### OLLAMA_NUM_PARALLEL Test

The harness sends multiple parallel requests and measures timing:

```
Estimated parallelism: ~4.8
(If value is close to 5, requests were parallel)
(If value is close to 1, requests were sequential)
```

- **Value ≈ number of requests**: Server handles requests in parallel
- **Value ≈ 1**: Server processes requests sequentially

### OLLAMA_MAX_LOADED_MODELS Test

The harness loads multiple models and checks how many stay in memory:

```
Maximum models observed running simultaneously: 2
This suggests OLLAMA_MAX_LOADED_MODELS might be: 2
```

This indicates the maximum number of models your Ollama instance keeps loaded.

## Common Scenarios

### Testing a Remote Ollama Instance

```bash
python ollama_config_tester.py --url http://remote-server:11434
```

Or using the runner script:

**Windows:**
```cmd
run_test.bat behavioral http://remote-server:11434
```

**Linux/Mac:**
```bash
./run_test.sh behavioral http://remote-server:11434
```

### Adjusting Parallel Test Intensity

Test with more parallel requests:

```bash
python ollama_config_tester.py --parallel-requests 10
```

### Running Examples

See programmatic usage examples:

```bash
python example_usage.py
```

Or run specific examples:
```bash
python example_usage.py 1  # Basic query
python example_usage.py 2  # Behavioral test
python example_usage.py 3  # Custom workflow
```

## Troubleshooting

### "Failed to connect to Ollama server"

1. Verify Ollama is running: `ollama serve`
2. Check the port (default: 11434)
3. Try accessing: `http://localhost:11434/api/version` in your browser

### "No models available for testing"

Install at least one model:
```bash
ollama pull llama2
# or
ollama pull mistral
```

### "Need at least 2 models to test OLLAMA_MAX_LOADED_MODELS"

For full testing, install multiple models:
```bash
ollama pull llama2
ollama pull mistral
```

### Connection Timeout

Increase timeout in the config file or modify the scripts to use a longer timeout value.

## Next Steps

1. **Review Results**: Check the JSON output for detailed test results
2. **Modify Configuration**: Edit `config.json` to set expected values
3. **Validate Configuration**: Use `run_with_config.py` to compare expected vs actual
4. **Integrate**: Use the test harness classes in your own Python scripts (see `example_usage.py`)

## Getting Help

- Review the main [README.md](README.md) for detailed documentation
- Check [example_usage.py](example_usage.py) for code examples
- Review the source code comments in the Python files

## What's Next?

Once you've successfully run the tests, you can:

1. **Automate Testing**: Add to your CI/CD pipeline
2. **Monitor Configuration**: Set up regular checks
3. **Compare Environments**: Test dev vs production configurations
4. **Optimize Settings**: Adjust Ollama configuration based on test results

Happy Testing! 🚀

