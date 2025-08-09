import textwrap

pyproject_lark_grammar = textwrap.dedent(r"""
start: program

program: header statement*

header: os_decl framework_decl

statement: project_decl
         | database_decl
         | git_init

os_decl: "OS" os_type
framework_decl: "framework" framework_type
project_decl: "project" IDENT
database_decl: "database" db_type
git_init: "init" "git"

os_type: "Linux" | "Windows" | "macOS"
framework_type: "Flask" | "Streamlit"
db_type: "SQLite" | "Postgres"

IDENT: /[a-zA-Z_][a-zA-Z0-9_-]*/

%import common.WS
%ignore WS
""")


import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# 1) Put the Lark grammar here

client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

SYSTEM_COLLECT = """You are a helpful assistant that interviews the user to set up a Python project.
Ask only for missing fields, one or two at a time, until you have:
- OS: Linux | Windows | macOS
- framework: Flask | Streamlit
- project name (IDENT)
- auth: with-auth yes/no
- database: SQLite | Postgres
- environment name (IDENT)
- env vars: list of KEY=VALUE (values may be quoted)

When finished, return a compact JSON summary with keys:
{"os": "...", "framework": "...", "project": "...", "auth": true|false,
 "database": "...", "envname": "...", "env": ["KEY=VALUE", ...]}
No extra text.
"""

SYSTEM_RENDER = """You will generate a PyProjectDSL program from a provided JSON spec.
Rules:
- OS and framework first, exactly once each.
- Order and syntax:
  OS <os>
  framework <Framework>
  project <Name>
  [with-auth]                (only if auth=true)
  database <DbType>
  environment <envname>
  init git
  [zero or more: env-var KEY=VALUE]
- Use newline separators only (no semicolons unless asked).
- No comments or extra text: output only the program text."""

def generate_dsl_from_statement(user_statement: str) -> str:
    """
    Accept a natural language statement and generate DSL script directly
    using ChatGPT's structured output capability with Lark grammar.
    """
    system_prompt = """You are a PyProjectDSL generator. Given a natural language description of a project setup, 
generate a valid DSL program following the Lark grammar provided.

The DSL must include:
- OS (Linux/Windows/macOS) 
- framework (Flask/Streamlit)
- project name
- Optional: database, environment, git init, env-vars

Use the grammar constraints to ensure valid output."""

    resp = client.responses.create(
        model="gpt-5",
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Generate a PyProjectDSL program for: {user_statement}"},
        ],
        tools=[{
            "type": "custom",
            "name": "pyproject_dsl",
            "description": "Emit a PyProjectDSL program following the Lark grammar.",
            "format": {
                "type": "grammar",
                "syntax": "lark",
                "definition": pyproject_lark_grammar
            }
        }],
        parallel_tool_calls=False
    )

    # Extract the DSL output from the structured response
    for item in resp.output:
        if getattr(item, "type", None) == "tool" and item.name == "pyproject_dsl":
            return item.input

    # Fallback if SDK shape differs:
    try:
        return resp.output[1].input
    except Exception:
        return resp.output_text

def collect_spec():
    # Phase A: free-form interview to get the spec as JSON.
    messages = [
        {"role": "system", "content": SYSTEM_COLLECT},
        {"role": "user", "content": "I want to set up a project."}
    ]

    print("Bot: Let's begin. Which OS (Linux/Windows/macOS)?")
    while True:
        user = input("You: ").strip()
        messages.append({"role": "user", "content": user})
        resp = client.chat.completions.create(
            model="gpt-4o", temperature=0.2, messages=messages
        )
        msg = resp.choices[0].message.content.strip()

        # Heuristic: once the model returns the JSON summary, it will start with '{'
        if msg.startswith("{"):
            return msg
        else:
            print("Bot:", msg)

def render_dsl(spec_json: str) -> str:
    # Phase B: call Responses API with our Lark grammar tool.
    # The model must produce output matching the grammar => valid DSL.
    resp = client.responses.create(
        model="gpt-5",
        input=[
            {"role": "system", "content": SYSTEM_RENDER},
            {"role": "user", "content": f"Here is the spec JSON:\n{spec_json}\n\nOutput only the DSL program."},
        ],
        tools=[{
            "type": "custom",
            "name": "pyproject_dsl",
            "description": "Emit a PyProjectDSL program following the Lark grammar.",
            "format": {
                "type": "grammar",
                "syntax": "lark",
                "definition": pyproject_lark_grammar
            }
        }],
        parallel_tool_calls=False
    )

    # In grammar-constrained calls, the tool output is in the tool turn.
    # Most SDKs expose it as response.output[1].input (see your example).
    # Access pattern may vary by SDK version; adjust if needed.
    # Here, we scan outputs for the tool payload.
    for item in resp.output:
        if getattr(item, "type", None) == "tool" and item.name == "pyproject_dsl":
            return item.input

    # Fallback if SDK shape differs:
    try:
        return resp.output[1].input
    except Exception:
        # Last resort: return the main text
        return resp.output_text

if __name__ == "__main__":
    print("=== PyProjectDSL Generator ===")
    print("Enter a natural language description of your project setup:")
    print("Example: 'Create a Flask web app for macOS with SQLite database and git initialization'")
    print()
    
    user_statement = input("Your project description: ").strip()
    
    if not user_statement:
        print("No input provided. Exiting.")
        exit()
    
    print(f"\nGenerating DSL for: {user_statement}")
    print("Processing with ChatGPT structured output...")
    
    try:
        dsl_output = generate_dsl_from_statement(user_statement)
        print("\n=== GENERATED DSL ===")
        print(dsl_output)
        print("\n=== DSL Generation Complete ===")
    except Exception as e:
        print(f"Error generating DSL: {e}")
        print("\nFalling back to interactive mode...")
        
        # Fallback to original interactive mode
        spec_json = collect_spec()
        print("\n--- SPEC (JSON) ---\n", spec_json)
        dsl = render_dsl(spec_json)
        print("\n=== FINAL DSL ===\n" + dsl)
