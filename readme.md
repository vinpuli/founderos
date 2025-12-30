# Idea-to-BMC Agentic Pipeline

An intelligent multi-agent system that transforms business ideas into comprehensive Business Model Canvases using design thinking principles, market simulation, and financial modeling.

## 🎯 Features

- **11 Specialized Agents** working in orchestrated pipeline
- **Hybrid LLM Architecture**: Claude API for complex reasoning + Open-source models for specific tasks
- **Design Thinking Integration**: Empathy maps, personas, iterative refinement
- **Market Simulation**: Bass diffusion model, demand forecasting, willingness-to-pay analysis
- **Financial Modeling**: Cost structure, revenue projections, unit economics, break-even analysis
- **Quality Validation**: Automated BMC completeness and consistency checking
- **Iterative Refinement**: Automatic improvement loops based on quality scores
- **Interactive Visualizations**: HTML-based BMC and financial charts

## 📋 Prerequisites

- Python 3.10+
- Anthropic API key (for Claude)
- Ollama (for local models)
- 8GB+ RAM (16GB recommended)
- GPU optional (for faster local model inference)

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd idea-to-bmc-pipeline

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Pull required models
ollama pull llama3:8b
ollama pull mistral:7b
ollama pull phi3:mini
```

### 2. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your Anthropic API key
nano .env  # or use your preferred editor
```

### 3. Run the Pipeline

```bash
# Basic usage
python main.py --idea "A mobile app that uses AI to help people reduce food waste by suggesting recipes based on ingredients they have"

# With visualization
python main.py --idea "Your idea here" --visualize

# From file
python main.py --file my_idea.txt --output results.json --visualize
```

## 📊 Agent Architecture

### Tier 1: Claude API (Complex Reasoning)
- **Orchestrator Agent**: Pipeline flow control and decision-making
- **Empathy & Research Agent**: Persona creation, empathy mapping
- **Market Intelligence Agent**: Competitive analysis, market research
- **Ideation Agent**: Solution generation, creative thinking

### Tier 2: Open-Source Medium (Llama 3 8B / Mistral 7B)
- **Idea Analyzer Agent**: Structured information extraction
- **Strategy Agent**: Go-to-market and operational planning
- **BMC Agent**: Business Model Canvas synthesis
- **Validation Agent**: Quality assurance and gap analysis

### Tier 3: Specialized/Deterministic
- **Simulation Agent**: Market dynamics, demand forecasting (Phi-3 Mini + NumPy)
- **Financial Agent**: Financial calculations (Pure Python)
- **Learning Agent**: Pattern recognition, optimization (scikit-learn)

## 🔄 Pipeline Stages

```
1. Idea Intake & Analysis
   ↓
2. Empathy & User Research (Design Thinking)
   ↓
3. Market & Competitive Intelligence
   ↓
4. Solution Ideation (SCAMPER, Design Thinking)
   ↓
5. Market Simulation & Testing
   ↓
6. Financial Modeling
   ↓
7. Strategy & Planning
   ↓
8. BMC Generation
   ↓
9. Validation & Quality Check
   ↓
10. Iteration (if needed) or Complete
```

## 💡 Example Usage

### Python API

```python
from src.pipeline.executor import PipelineExecutor

# Initialize executor
executor = PipelineExecutor()

# Run pipeline
idea = """
A subscription service that delivers personalized 
learning kits for children aged 5-12, combining 
physical materials with AR experiences
"""

result = executor.execute(idea)

# Access results
bmc = result["final_bmc"]
quality = result["quality_score"]
personas = result["personas"]
financial = result["unit_economics"]

# Save results
executor.save_results(result, "my_bmc.json")
```

### CLI Examples

```bash
# Detailed idea with file
cat << EOF > idea.txt
I want to create a platform that connects local farmers 
directly with restaurants, eliminating middlemen and 
ensuring fresh produce delivery within 24 hours. The 
platform would handle logistics, quality control, and 
payments.
EOF

python main.py --file idea.txt --visualize --log-level DEBUG

# Quick test
python main.py --idea "AI-powered fitness coach app" --output fitness_bmc.json

# Multiple ideas batch processing
for idea_file in ideas/*.txt; do
  python main.py --file "$idea_file" --output "results/$(basename $idea_file .txt)_bmc.json"
done
```

## 📁 Output Structure

```json
{
  "metadata": {
    "timestamp": "2025-01-15T10:30:00",
    "processing_time": 45.3,
    "quality_score": 85.5,
    "iterations": 1
  },
  "idea": {
    "original": "...",
    "parsed": {
      "core_problem": "...",
      "solution": "...",
      "target_audience": ["..."]
    }
  },
  "business_model_canvas": {
    "customer_segments": [...],
    "value_propositions": [...],
    "channels": [...],
    "customer_relationships": [...],
    "revenue_streams": [...],
    "key_resources": [...],
    "key_activities": [...],
    "key_partnerships": [...],
    "cost_structure": {...}
  },
  "validation": {
    "completeness_score": 90,
    "consistency_score": 85,
    "quality_score": 87.5,
    "gaps": [],
    "recommendations": [...]
  },
  "market_analysis": {...},
  "financial_projections": {...}
}
```

## ⚙️ Configuration Options

### Model Selection

Edit `config/settings.py` to change model assignments:

```python
AGENT_MODEL_MAPPING = {
    "orchestrator": "claude",           # Use Claude
    "empathy_research": "claude",       # Use Claude
    "idea_analyzer": "llama3",          # Use Llama 3
    "validation": "mistral",            # Use Mistral
    # ... customize as needed
}
```

### Pipeline Parameters

```python
# In .env file
MAX_ITERATIONS=3              # Maximum refinement iterations
ENABLE_CACHING=true          # Cache LLM responses
LOG_LEVEL=INFO               # Logging verbosity

# Ollama settings
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_TIMEOUT=300

# Model paths
LLAMA3_MODEL=llama3:8b
MISTRAL_MODEL=mistral:7b
PHI3_MODEL=phi3:mini
```

## 🧪 Testing

```bash
# Run tests
pytest tests/

# Test specific agent
pytest tests/test_agents.py::test_idea_analyzer

# Test with coverage
pytest --cov=src tests/
```

## 📈 Performance & Cost

### Estimated Costs (per pipeline run)

| Component | Cost |
|-----------|------|
| Claude API calls (4 agents × 3 calls avg) | $0.20-0.40 |
| Ollama models (self-hosted) | $0.00 |
| **Total per run** | **$0.20-0.40** |

### Processing Time

- Simple ideas: 30-60 seconds
- Complex ideas: 1-3 minutes
- With iterations: 2-5 minutes

### Resource Requirements

- **Minimum**: 8GB RAM, CPU-only
- **Recommended**: 16GB RAM, RTX 3060 or better
- **Optimal**: 32GB RAM, RTX 3090/4090 or A100

## 🔧 Troubleshooting

### Ollama Connection Issues

```bash
# Check Ollama is running
ollama list

# Restart Ollama
ollama serve

# Test model
ollama run llama3:8b "hello"
```

### Claude API Issues

```bash
# Verify API key
echo $ANTHROPIC_API_KEY

# Test with curl
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "content-type: application/json" \
  -d '{"model":"claude-sonnet-4-20250514","max_tokens":100,"messages":[{"role":"user","content":"test"}]}'
```

### Memory Issues

```bash
# Reduce batch size for local models
# In model_loader.py, add:
model = AutoModelForCausalLM.from_pretrained(
    model_name,
    device_map="auto",
    torch_dtype="auto",
    max_memory={0: "6GB"}  # Limit GPU memory
)
```

## 🎨 Customization

### Adding Custom Agents

```python
# src/agents/my_custom_agent.py
from src.agents.base_agent import BaseAgent

class MyCustomAgent(BaseAgent):
    def create_prompt(self, state):
        return f"Analyze: {state['idea_text']}"
    
    def parse_response(self, response, state):
        return {"custom_field": response}

# Register in graph_builder.py
self.agents["my_custom"] = MyCustomAgent(
    name="my_custom",
    llm=model_loader.get_model("llama3")
)
```

### Custom Prompts

Edit `src/utils/prompt_templates.py`:

```python
class PromptTemplates:
    MY_CUSTOM_PROMPT = """
    Your custom prompt here with {variable_placeholders}
    """
```

## 📚 Documentation

- [Agent Architecture](docs/agents.md)
- [Pipeline Design](docs/pipeline.md)
- [Financial Modeling](docs/financial.md)
- [Simulation Methods](docs/simulation.md)
- [API Reference](docs/api.md)

## 🤝 Contributing

Contributions welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md)

## 📄 License

MIT License - see [LICENSE](LICENSE)

## 🙏 Acknowledgments

- Anthropic Claude for reasoning capabilities
- Meta Llama 3 for open-source alternatives
- LangChain & LangGraph for agent orchestration
- Design Thinking methodology from Stanford d.school

## 📞 Support

- Issues: [GitHub Issues](https://github.com/yourusername/idea-to-bmc/issues)
- Discussions: [GitHub Discussions](https://github.com/yourusername/idea-to-bmc/discussions)
- Email: support@example.com

## 🗺️ Roadmap

- [ ] Real-world market testing integration
- [ ] Fine-tuned models for specific domains
- [ ] Multi-language support
- [ ] Web UI dashboard
- [ ] Integration with business planning tools
- [ ] Collaborative features for teams
- [ ] Export to PowerPoint/PDF
- [ ] Historical tracking and versioning