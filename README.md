# PyProjectDSL Generator

A natural language to Domain Specific Language (DSL) generator that uses ChatGPT's structured output capability with Lark grammar constraints to generate valid project setup scripts.

## Features

- 🤖 **Natural Language Input**: Describe your project in plain English
- 🎯 **Structured Output**: Uses ChatGPT's grammar-constrained generation
- 📝 **Valid DSL**: Generates syntactically correct DSL scripts
- 🔄 **Fallback Mode**: Interactive interview mode if structured output fails
- ⚡ **Fast**: Single input generates complete project configuration

## Prerequisites

- Python 3.7 or higher
- OpenAI API key
- Internet connection for API calls

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   - Copy the example environment file:
     ```bash
     cp .env_example .env
     ```
   - Edit `.env` and add your OpenAI API key:
     ```bash
     OPENAI_API_KEY=your_actual_openai_api_key_here
     ```

## Getting Your OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in to your account
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and paste it in your `.env` file

## Usage

Run the generator:
```bash
python parse.py
```

### Example Usage

**Input**: 
```
Create a Flask web app for macOS with SQLite database and git initialization
```

**Generated DSL Output**:
```
OS macOS
framework Flask
project flask_web_app
database SQLite
init git
```

### More Examples

- `"Build a Streamlit dashboard for Linux with Postgres"`
- `"Create a Windows Flask API with SQLite"`
- `"Make a macOS web app with git initialization"`

## Supported DSL Elements

### Required (Header)
- **OS**: `Linux`, `Windows`, `macOS`
- **Framework**: `Flask`, `Streamlit`

### Optional (Statements)
- **Project name**: `project <name>`
- **Database**: `database SQLite` or `database Postgres`
- **Git initialization**: `init git`

## How It Works

1. **Input Processing**: Takes natural language description
2. **LLM Generation**: Uses ChatGPT with Lark grammar constraints
3. **Structured Output**: Ensures valid DSL syntax
4. **Fallback**: Interactive mode if structured generation fails

## Technical Details

- **Grammar**: Uses simplified Lark grammar for compatibility
- **API**: OpenAI GPT-4o with structured output
- **Validation**: Grammar-constrained generation ensures validity
- **Error Handling**: Graceful fallback to interactive mode

## File Structure

```
.
├── parse.py           # Main application
├── requirements.txt   # Python dependencies
├── .env              # Environment variables (create from .env_example)
├── .env_example      # Example environment file
└── README.md         # This file
```

## Troubleshooting

### Common Issues

1. **API Key Error**: Make sure your OpenAI API key is correctly set in `.env`
2. **Grammar Error**: If structured output fails, the app will fallback to interactive mode
3. **Network Error**: Check your internet connection

### Error Messages

- `Error generating DSL`: Usually indicates API key or network issues
- `Invalid grammar`: Grammar compatibility issue (fallback mode will activate)

## Contributing

Feel free to:
- Report bugs
- Suggest new DSL elements
- Improve the grammar
- Add new framework support

## License

This project is open source. Feel free to use and modify as needed.

## Support

If you encounter issues:
1. Check your API key is valid
2. Ensure all dependencies are installed
3. Try the fallback interactive mode
4. Check your internet connection
