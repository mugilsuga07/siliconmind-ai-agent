# SiliconMind - AI-Powered Semiconductor Intelligence Agent

An autonomous AI agent that transforms semiconductor market research through real-time data analysis and intelligent reasoning. Built for executives who need instant competitive intelligence without manual research.

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-green.svg)](https://openai.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## What is SiliconMind?

SiliconMind is an **AI Agent** that autonomously gathers semiconductor industry intelligence and generates executive-level reports. Unlike simple chatbots that just answer questions, SiliconMind **takes action** - it researches, analyzes, and delivers structured business insights.

### Live Demo Screenshots

**Real-time NVIDIA Market Analysis:**
![NVIDIA Analysis](screenshots/nvidia-analysis.png)
*Query: "How is NVIDIA's new release going to affect the market"*

**AMD Product Intelligence:**
![AMD Intelligence](screenshots/amd-intelligence.png)
*Query: "What's new with AMD"*

**GPU Competitive Analysis:**
![GPU Comparison](screenshots/gpu-comparison.png)
*Query: "Compare AMD and NVIDIA's GPU"*

### Key Capabilities

- **Autonomous Research**: Automatically gathers data from multiple sources without human intervention
- **Intelligent Reasoning**: Breaks down complex queries and executes multi-step analysis plans  
- **Real-time Data**: Processes live news feeds and financial market data
- **Executive Reports**: Generates structured summaries with actionable insights
- **Smart Query Processing**: Understands natural language requests and selects appropriate tools

## Use Cases

**For Semiconductor Executives:**
- "What's the latest on NVIDIA's AI chip developments?"
- "Compare AMD and Intel's recent GPU announcements"
- "Analyze TSMC's market position and recent partnerships"
- "What are the emerging trends in semiconductor manufacturing?"

**Output Examples:**
- Executive summaries with key findings
- Competitive analysis tables
- Market trend insights
- Source citations and confidence scores

## Tech Stack

**Core Technologies:**
- **Python** - Backend logic and data processing
- **Streamlit** - Interactive web interface
- **OpenAI GPT-4** - Natural language processing and reasoning
- **pandas** - Data manipulation and analysis

**Data Sources:**
- **GNews API** - Real-time semiconductor news
- **yfinance** - Stock market and financial data
- **Alpha Vantage** - Market sentiment analysis

**Architecture:**
- **Modular Design** - Separate reasoning, data, and UI components
- **REST API Integration** - External data source connectivity
- **Session Management** - Conversation history and state tracking

## Installation

### Prerequisites
- Python 3.8 or higher
- API keys for OpenAI, GNews, and Alpha Vantage

### Quick Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/siliconmind.git
   cd siliconmind
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure API keys**
   ```bash
   cp config/env_example.txt .env
   # Edit .env with your actual API keys
   ```

4. **Run the application**
   ```bash
   streamlit run app/main.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## Configuration

Create a `.env` file in the project root:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4

# News Data Source
GNEWS_API_KEY=your_gnews_api_key_here

# Financial Data Source
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
```

### Getting API Keys

| Service | Purpose | How to Get |
|---------|---------|------------|
| [OpenAI](https://platform.openai.com) | AI reasoning and analysis | Create account → API keys |
| [GNews](https://gnews.io) | Real-time news data | Sign up → Dashboard → API key |
| [Alpha Vantage](https://www.alphavantage.co) | Financial market data | Free registration → API key |

## Usage

### Basic Query
1. Type your question in natural language
2. Click "Generate" 
3. Watch the AI agent work autonomously
4. Review the structured report

### Example Queries

**Company Analysis:**
- "What's new with NVIDIA this month?"
- "Analyze Intel's recent earnings and market position"

**Competitive Intelligence:**
- "Compare AMD and NVIDIA's GPU strategies"
- "How is TSMC positioned against Samsung in foundry services?"

**Market Trends:**
- "What are the latest developments in AI chip manufacturing?"
- "Analyze the semiconductor supply chain situation"

## Architecture

```
SiliconMind/
├── app/
│   ├── agent/          # AI reasoning and analysis
│   │   ├── core.py     # Main AI agent logic
│   │   ├── reasoning.py # Query decomposition and planning
│   │   ├── toolkit.py   # Data gathering tools
│   │   └── reporting.py # Executive report generation
│   ├── data/           # External data sources
│   │   ├── news_api.py     # News data integration
│   │   └── financial_api.py # Financial data integration
│   ├── ui/             # User interface
│   │   └── chat_interface.py # Streamlit UI components
│   ├── utils/          # Utilities and configuration
│   │   └── config.py   # Environment and settings
│   └── main.py         # Application entry point
├── config/
│   └── env_example.txt # Environment template
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## Development

### Running Tests
```bash
python test_setup.py
```

### Adding New Data Sources
1. Create new API class in `app/data/`
2. Add integration to `app/agent/toolkit.py`
3. Update configuration in `app/utils/config.py`

### Customizing Analysis
- Modify reasoning prompts in `app/agent/reasoning.py`
- Add new report formats in `app/agent/reporting.py`
- Extend company databases in `app/agent/toolkit.py`

## Features

### AI Agent Capabilities
- **Query Understanding**: Interprets natural language business questions
- **Tool Selection**: Automatically chooses appropriate data sources
- **Multi-step Reasoning**: Executes complex analysis workflows
- **Data Synthesis**: Combines information from multiple sources
- **Report Generation**: Creates structured executive summaries

### Data Processing
- **Real-time News**: Latest semiconductor industry developments
- **Financial Analysis**: Stock performance and market sentiment
- **Company Intelligence**: Corporate announcements and strategies
- **Market Trends**: Industry-wide patterns and insights

### User Experience
- **Clean Interface**: Minimalist design focused on results
- **Fast Response**: Typically under 30 seconds for complex queries
- **Mobile Friendly**: Responsive design for all devices
- **Source Citations**: All insights linked to original sources

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Future Enhancements

- **Web Scraping**: Direct website analysis beyond APIs
- **Email Reports**: Scheduled intelligence briefings
- **Chart Generation**: Visual data representations
- **Multi-language Support**: Global semiconductor coverage
- **Custom Alerts**: Personalized monitoring and notifications

## Acknowledgments

- OpenAI for GPT-4 capabilities
- Streamlit for rapid web app development
- The semiconductor industry for providing fascinating data to analyze

---

**Made for semiconductor industry executives who need intelligent, automated market research.**