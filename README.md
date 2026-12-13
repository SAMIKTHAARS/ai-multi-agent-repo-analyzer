# AI-Powered Multi-Agent System for Automated Software Repository Analysis & Browser-Based Application Understanding

> **Internship Project — Happiest Minds Technologies (Bangalore)**
> **Role:** AI & ML Intern | **Domain:** Artificial Intelligence, Generative AI, Browser Automation, AWS Cloud

An AI-driven multi-agent engineering project designed to automate how developers onboard onto and understand existing software applications. By combining automated source-code repository analysis with an AI-powered frontend browser agent, the platform aims to inspect backend logic, database schemas, ER relationships, and live UI user journeys—consolidating findings into structured technical documentation.

---

## Table of Contents

1. [Problem Statement](#problem-statement)
2. [Implementation Scope & Repository Status](#implementation-scope--repository-status)
3. [System Architecture](#system-architecture)
4. [Agent Breakdown](#agent-breakdown)
5. [Frontend Browser Agent Deep Dive](#frontend-browser-agent-deep-dive)
6. [AWS Cloud Architecture & Services](#aws-cloud-architecture--services)
7. [Repository Structure](#repository-structure)
8. [Step-by-Step Setup & Execution Guide](#step-by-step-setup--execution-guide)
9. [Sample Outputs](#sample-outputs)
10. [Engineering Challenges & Solutions](#engineering-challenges--solutions)
11. [Roadmap & Next Steps](#roadmap--next-steps)

---

## Problem Statement

When engineers join an existing software project, understanding the entire application manually requires significant effort:

- Downloading and reading thousands of lines of source code across backend modules
- Tracing database tables, columns, primary/foreign keys, and relationships
- Mapping API endpoints, request/response flows, and business logic
- Running the application, navigating frontend pages, and observing live UI behavior
- Writing and maintaining technical architecture documentation

This project addresses that bottleneck by dividing the analysis across specialized AI agents coordinated through a central orchestration workflow—bridging **static source-code understanding** with **live browser-based frontend inspection**.

---

## Implementation Scope & Repository Status

To keep documentation transparent and accurate, here is the distinction between what is currently implemented in this repository and the broader multi-agent system architecture designed during the internship:

| Component / Phase | Status | Details |
| :--- | :--- | :--- |
| **Phase 1: AWS Bedrock AgentCore Browser Connectivity** | **Implemented** (`browser-agent/test.py`) | Connects Playwright (`sync_playwright`) over CDP WebSocket to AWS-managed Chromium via `bedrock_agentcore.tools.browser_client.browser_session("us-east-1")`, navigates to a target URL, and captures a screenshot (`agentcore-test-screenshot.png`). |
| **Phase 2: Browser Popup Dismissal & Login Automation** | **Implemented** (`browser-agent/frontend_agent.py`, `browser-agent/test_login.py`) | Ports core helper functions (`dismiss_popups()`, `perform_login()`, `_safe_is_visible()`) from the earlier Node.js `agent.js` prototype to Python + AgentCore Browser, and verifies them with `test_login.py` (`test-login-screenshot.png`). |
| **Phase 3: AI Decision Loop & S3 Upload in Python** | **Planned / Next** | Integrating the Amazon Bedrock (`amazon.nova-lite-v1:0`) decision loop, DOM extraction, step/screenshot limits, and S3 screenshot/log uploads into `frontend_agent.py`. |
| **Earlier Prototype: Node.js / Express Browser Agent** | **Prototyped Separately** | REST API (`POST /run-agent`) with Playwright, tool actions (`Navigate`, `Click`, `Screenshot`, `ExtractPage`, `UploadToS3`, `UploadLog`), S3 storage (`front-end-agent1`), and an Angular TaskTracker test frontend. |
| **Repository Analysis Agents (Orchestrator, Parser, DB, ER, Backend, Docs)** | **Architectural Design / Parallel Modules** | Logical multi-agent pipeline designed for end-to-end GitHub repo + live frontend analysis. |

---

## System Architecture

The end-to-end logical architecture accepts a **GitHub Repository URL** and a **Website URL**, coordinates specialized analysis agents, and generates consolidated technical documentation:

```mermaid
flowchart TD
    User["User Input\n(GitHub Repository URL + Website URL)"] --> Orchestrator["Python Orchestrator Agent\n(main.py workflow controller)"]

    Orchestrator --> Parser["Python Parser Agent\n(Repo scan, languages, file structure)"]
    Parser --> DB["Python Database Agent\n(Tables, PKs, FKs, schemas)"]
    Parser --> Backend["Python Backend Agent\n(APIs, services, business logic)"]
    DB --> ER["Python ER Diagram Agent\n(Mermaid ER syntax generation)"]

    Orchestrator --> Frontend["Frontend Browser Agent\n(AWS Bedrock AgentCore + Playwright)"]
    Frontend --> S3["Amazon S3\n(Screenshots & Execution Logs)"]

    Backend --> Docs["Python Documentation Agent\n(Consolidates architecture & flows)"]
    ER --> Docs
    Frontend --> Docs
    Docs --> Output["Final Output\n(Architecture Report, ER Diagram, User Journeys, Screenshots)"]
```

---

## Agent Breakdown

### 1. Python Orchestrator Agent (Central Controller)
- Accepts the GitHub repository URL and target website URL from the user.
- Downloads/prepares the repository and initiates the analysis pipeline.
- Invokes specialized agents, passes structured context between stages, and aggregates the final report.

### 2. Python Parser Agent
- Scans repository files and identifies programming languages and directory structures.
- Filters key source files and extracts structural code metadata for downstream agents.

### 3. Python Database Agent
- Locates database models, migrations, and schema definitions.
- Extracts table names, columns, attributes, primary keys, foreign keys, and table relationships.

### 4. Python ER Diagram Agent
- Converts extracted database entities and relationships into visual Entity-Relationship diagrams using **Mermaid** syntax:

```mermaid
erDiagram
    USER {
        int user_id PK
        string name
        string email
    }
    ORDER {
        int order_id PK
        int user_id FK
    }
    PRODUCT {
        int product_id PK
        string product_name
    }
    ORDER_ITEM {
        int order_id FK
        int product_id FK
    }
    USER ||--o{ ORDER : places
    ORDER ||--|{ ORDER_ITEM : contains
    PRODUCT ||--o{ ORDER_ITEM : belongs_to
```

### 5. Python Backend Agent
- Analyzes server-side modules, API routes, request/response structures, services, and business logic.
- Maps how user actions trigger backend endpoints and interact with database entities.

### 6. Frontend Browser Agent (Core Focus of This Repository)
Acts as the system's **eyes and hands** on the running application—bridging static code analysis with actual UI behavior:
- **Managed Browser Execution:** Uses **AWS Bedrock AgentCore Browser** (`us-east-1`) connected via Playwright CDP instead of maintaining a local Chromium binary.
- **Popup & Consent Handling (`dismiss_popups`):** Automatically detects and dismisses common cookie/consent banners (`Accept`, `Accept All`, `Close`).
- **Automated Authentication (`perform_login`):** Detects email/username and password inputs using broad resilient selectors, fills credentials safely, locates submit/sign-in buttons, and tracks post-login navigation.
- **Earlier Node.js Prototype Capabilities (`POST /run-agent`):** Designed around discrete agent tools (`Navigate`, `Click`, `Screenshot`, `ExtractPage`, `UploadToS3`, `UploadLog`), navigation state tracking (visited URLs, interactive buttons/links, failed actions), and step/screenshot loop caps.

### 7. Python Documentation Agent
- Aggregates backend insights, database analysis, Mermaid ER diagrams, and frontend user journeys/screenshots into structured technical documentation.

---

## Frontend Browser Agent Deep Dive

### Why Move from Local Chromium to AWS Bedrock AgentCore Browser?
1. **No Local Browser Dependencies:** Avoids bundling and maintaining Chromium binaries across developer machines, corporate networks, or serverless/containerized environments.
2. **AWS-Managed Isolation:** `browser_session("us-east-1")` provisions a managed Chromium session on AWS and returns authenticated WebSocket CDP headers (`client.generate_ws_headers()`).
3. **Standard Playwright Compatibility:** Connects cleanly with `playwright.chromium.connect_over_cdp(ws_url, headers=headers)`, allowing existing Playwright locator and screenshot logic to run seamlessly.

### Implemented Functions in `browser-agent/frontend_agent.py`

| Function | Signature | Responsibility |
| :--- | :--- | :--- |
| `dismiss_popups` | `dismiss_popups(page: Page) -> bool` | Checks common consent/popup button selectors (`text="Accept"`, `text="Accept All"`, `text="Close"`) and clicks the first visible match. |
| `perform_login` | `perform_login(page: Page, credentials: dict) -> None` | Validates `username` and `password`, detects login inputs (`email`, `user`, `text`, `password`), fills credentials, clicks the submit/login button, and waits for `domcontentloaded`. |
| `_safe_is_visible` | `_safe_is_visible(locator) -> bool` | Safely checks element visibility without raising exceptions when elements are absent (matching JS `.catch(() => false)` semantics). |

---

## AWS Cloud Architecture & Services

| AWS Service | Role in the Project |
| :--- | :--- |
| **Amazon Bedrock AgentCore** | Managed cloud Chromium browser environment (`bedrock_agentcore.tools.browser_client`) accessed via CDP WebSocket in `us-east-1`. |
| **Amazon Bedrock** | Foundation model access—configured with **Amazon Nova Lite** (`amazon.nova-lite-v1:0`) for AI reasoning and action selection. |
| **Amazon S3** | Object storage for captured screenshots, execution logs (`front-end-agent1/screenshots/` and `front-end-agent1/logs/`), and prototype frontend hosting (Angular TaskTracker). |
| **AWS Lambda** | Serverless execution architecture explored for agent deployment. |
| **AWS IAM** | Roles and least-privilege policies for Bedrock, AgentCore Browser, and S3 access. |
| **AWS CDK** | Infrastructure-as-Code exploration for provisioning cloud resources. |

### Planned S3 Output Structure (`front-end-agent1`)

```text
front-end-agent1/
├── screenshots/
│   ├── screenshot-001.png
│   ├── screenshot-002.png
│   └── screenshot-003.png
└── logs/
    ├── execution-001.json
    ├── execution-002.json
    └── execution-003.json
```

---

## Repository Structure

```text
browser-agent/
├── .gitignore
├── README.md
├── requirements.txt
└── browser-agent/
    ├── frontend_agent.py             # Phase 2: Python port of dismiss_popups() & perform_login()
    ├── test.py                       # Phase 1: AgentCore Browser + Playwright CDP connection test
    ├── test_login.py                 # Phase 2: Manual verification of popup dismissal & login flow
    ├── agentcore-test-screenshot.png # Sample screenshot captured by test.py
    └── test-login-screenshot.png     # Sample screenshot captured by test_login.py
```

---

## Step-by-Step Setup & Execution Guide

### Prerequisites

- **Python:** 3.11 – 3.13
- **AWS Account & Credentials:** Configured locally with permissions for **Amazon Bedrock AgentCore Browser** in **`us-east-1`**
- **AWS CLI** (recommended for credential configuration)

### Step 1: Clone the Repository

```bash
git clone https://github.com/SAMIKTHAARS/ai-multi-agent-repo-analyzer.git
cd ai-multi-agent-repo-analyzer
```

### Step 2: Create and Activate a Virtual Environment

**Using `venv` (Windows PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Using `venv` (macOS / Linux):**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Or using `uv`:**
```bash
uv venv
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

> **Note:** Because `test.py` and `test_login.py` connect to AWS-managed Chromium via `connect_over_cdp()`, you do **not** need a local Chromium browser binary for AgentCore sessions. If you also want local Playwright browser fallback, run `playwright install chromium`.

### Step 4: Configure AWS Credentials (`us-east-1`)

Ensure your environment has valid AWS credentials with Bedrock AgentCore permissions:

```bash
aws configure
```

Or export temporary/session environment variables:

```powershell
# Windows PowerShell
$env:AWS_ACCESS_KEY_ID="your-access-key"
$env:AWS_SECRET_ACCESS_KEY="your-secret-key"
$env:AWS_DEFAULT_REGION="us-east-1"
```

### Step 5: Run Phase 1 — AgentCore Browser Connection Test

Navigate into the `browser-agent` folder and run `test.py`:

```bash
cd browser-agent
python test.py
```

**What this does:**
1. Starts a managed browser session via `browser_session("us-east-1")`.
2. Generates authenticated CDP WebSocket URL and headers.
3. Connects Playwright Chromium over CDP and navigates to `https://playwright.dev`.
4. Prints the page title and saves `agentcore-test-screenshot.png`.

### Step 6: Run Phase 2 — Popup Dismissal & Login Flow Test

From inside `browser-agent/`:

```bash
python test_login.py
```

**What this does:**
1. Opens an AgentCore Browser session and navigates to `https://playwright.dev`.
2. Calls `dismiss_popups(page)` to clear any cookie/consent overlays.
3. Calls `perform_login(page, {"username": "test@example.com", "password": "testpass"})`—safely detecting that no login form is present without crashing.
4. Saves `test-login-screenshot.png`.

To test against an authenticated site, update the target URL and credentials in `test_login.py` (prefer loading credentials from environment variables rather than hardcoding secrets).

---

## Sample Outputs

- **Phase 1 Test Output (`test.py`):** [`browser-agent/agentcore-test-screenshot.png`](browser-agent/agentcore-test-screenshot.png)
- **Phase 2 Login Flow Test Output (`test_login.py`):** [`browser-agent/test-login-screenshot.png`](browser-agent/test-login-screenshot.png)

---

## Engineering Challenges & Solutions

| Challenge | Root Cause & Resolution |
| :--- | :--- |
| **AWS IAM & CDK S3 403 Errors** | Encountered permission blocks during CDK asset uploads and S3 writes; resolved by reviewing IAM policies and bucket access permissions. |
| **Corporate Network / Zscaler TLS Errors** | Hit `UNABLE_TO_GET_ISSUER_CERT_LOCALLY` behind corporate SSL inspection; navigated proxy/certificate configuration during local testing. |
| **Popup & Dynamic Form Detection** | Cookie banners and varying input attributes caused brittle selectors; implemented resilient multi-selector matching and `_safe_is_visible()` guards. |
| **Preventing Infinite Agent Loops** | Browser agents can repeatedly click the same element; addressed in the prototype design with explicit step caps, screenshot caps, and visited-URL tracking. |
| **Model Access & Selection** | Switched to **Amazon Nova Lite** (`amazon.nova-lite-v1:0`) after encountering model/payment-access constraints on alternative Bedrock models. |
| **Local Browser Constraints** | Migrated from local Chromium automation toward **AWS Bedrock AgentCore Browser** for managed cloud execution via Playwright CDP. |

---

## Roadmap & Next Steps

- [ ] Add Amazon Bedrock (`amazon.nova-lite-v1:0`) AI action-selection loop to `frontend_agent.py`
- [ ] Add DOM extraction (`ExtractPage`) and step/screenshot limiters to the Python agent
- [ ] Integrate `boto3` S3 uploads for screenshots and JSON execution logs (`front-end-agent1`)
- [ ] Connect `frontend_agent.py` into the Python Orchestrator pipeline alongside the Parser, Database, Backend, ER Diagram, and Documentation agents
