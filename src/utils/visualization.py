# ============================================================================
# FILE: src/utils/visualization.py
# ============================================================================

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from typing import Dict, Any
from pathlib import Path


class BMCVisualizer:
    """Creates visualizations for Business Model Canvas"""
    
    def __init__(self):
        self.colors = {
            "customer": "#FF6B6B",
            "value": "#4ECDC4",
            "channel": "#45B7D1",
            "relationship": "#96CEB4",
            "revenue": "#FFEAA7",
            "resource": "#DFE6E9",
            "activity": "#74B9FF",
            "partnership": "#A29BFE",
            "cost": "#FD79A8"
        }
    
    def create_bmc_visualization(self, bmc: Dict[str, Any], output_path: str):
        """Create a clean, modern HTML/CSS visualization of the BMC"""
        
        def format_content(data):
            if not data: return "<li>TBD</li>"
            if isinstance(data, list):
                return "\n".join([
                    f"<li>{item.get('name', item.get('type', str(item)))}</li>"
                    if isinstance(item, dict) else f"<li>{str(item)}</li>"
                    for item in data
                ])
            if isinstance(data, dict):
                items = []
                for k, v in data.items():
                    key_label = k.replace('_', ' ').title()
                    if isinstance(v, list):
                        list_items = "".join([f"<li>{x}</li>" for x in v])
                        items.append(f"<li><strong>{key_label}:</strong><ul>{list_items}</ul></li>")
                    else:
                        items.append(f"<li><strong>{key_label}:</strong> {v}</li>")
                return "".join(items)
            return f"<li>{str(data)}</li>"

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Business Model Canvas</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #f8fafc;
            --border-color: #cfd8dc;
            --text-main: #1e293b;
            --text-muted: #64748b;
            --partnership-color: #f5f3ff;
            --activity-color: #eff6ff;
            --resource-color: #eff6ff;
            --value-color: #f0fdf4;
            --relationship-color: #fff7ed;
            --channel-color: #fff7ed;
            --customer-color: #fff1f2;
            --cost-color: #f8fafc;
            --revenue-color: #f8fafc;
        }}
        
        body {{
            font-family: 'Inter', system-ui, -apple-system, sans-serif;
            background-color: var(--bg-color);
            margin: 0;
            padding: 20px;
            color: var(--text-main);
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }}
        
        header {{
            margin-bottom: 25px;
            border-bottom: 2px solid #edf2f7;
            padding-bottom: 15px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        h1 {{
            margin: 0;
            font-size: 28px;
            font-weight: 800;
            color: #1a202c;
            letter-spacing: -0.025em;
        }}
        
        .bmc-grid {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 12px;
            margin-bottom: 12px;
        }}
        
        .block {{
            border: 1px solid var(--border-color);
            padding: 16px;
            display: flex;
            flex-direction: column;
            min-height: 250px;
            transition: all 0.2s;
        }}
        
        .block:hover {{
            box-shadow: inset 0 0 0 1px rgba(0,0,0,0.05);
        }}
        
        .block-title {{
            font-weight: 700;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 12px;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        
        .block-content {{
            flex: 1;
            font-size: 13px;
        }}
        
        ul {{
            margin: 0;
            padding-left: 18px;
        }}
        
        li {{
            margin-bottom: 6px;
            line-height: 1.5;
        }}
        
        .tall {{ grid-row: span 2; min-height: 512px; }}
        
        .key-partnerships {{ background-color: var(--partnership-color); }}
        .key-activities {{ background-color: var(--activity-color); }}
        .key-resources {{ background-color: var(--resource-color); }}
        .value-propositions {{ background-color: var(--value-color); }}
        .customer-relationships {{ background-color: var(--relationship-color); }}
        .channels {{ background-color: var(--channel-color); }}
        .customer-segments {{ background-color: var(--customer-color); }}
        
        .bottom-grid {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 12px;
        }}
        
        .cost-structure {{ background-color: var(--cost-color); }}
        .revenue-streams {{ background-color: var(--revenue-color); }}
        
        @media print {{
            body {{ padding: 0; background: white; }}
            .container {{ box-shadow: none; max-width: 100%; }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Business Model Canvas</h1>
            <div style="font-size: 12px; color: var(--text-muted);">Generated by Founderos AI</div>
        </header>
        
        <div class="bmc-grid">
            <!-- Column 1 -->
            <div class="block key-partnerships tall">
                <div class="block-title">🔗 Key Partnerships</div>
                <div class="block-content"><ul>{format_content(bmc.get('key_partnerships'))}</ul></div>
            </div>
            
            <!-- Column 2 -->
            <div style="display: flex; flex-direction: column; gap: 12px;">
                <div class="block key-activities" style="flex: 1;">
                    <div class="block-title">⚙️ Key Activities</div>
                    <div class="block-content"><ul>{format_content(bmc.get('key_activities'))}</ul></div>
                </div>
                <div class="block key-resources" style="flex: 1;">
                    <div class="block-title">🏗️ Key Resources</div>
                    <div class="block-content"><ul>{format_content(bmc.get('key_resources'))}</ul></div>
                </div>
            </div>
            
            <!-- Column 3 -->
            <div class="block value-propositions tall">
                <div class="block-title">💎 Value Propositions</div>
                <div class="block-content"><ul>{format_content(bmc.get('value_propositions'))}</ul></div>
            </div>
            
            <!-- Column 4 -->
            <div style="display: flex; flex-direction: column; gap: 12px;">
                <div class="block customer-relationships" style="flex: 1;">
                    <div class="block-title">🤝 Customer Relationships</div>
                    <div class="block-content"><ul>{format_content(bmc.get('customer_relationships'))}</ul></div>
                </div>
                <div class="block channels" style="flex: 1;">
                    <div class="block-title">🚚 Channels</div>
                    <div class="block-content"><ul>{format_content(bmc.get('channels'))}</ul></div>
                </div>
            </div>
            
            <!-- Column 5 -->
            <div class="block customer-segments tall">
                <div class="block-title">👥 Customer Segments</div>
                <div class="block-content"><ul>{format_content(bmc.get('customer_segments'))}</ul></div>
            </div>
        </div>
        
        <div class="bottom-grid">
            <div class="block cost-structure">
                <div class="block-title">💰 Cost Structure</div>
                <div class="block-content"><ul>{format_content(bmc.get('cost_structure'))}</ul></div>
            </div>
            <div class="block revenue-streams">
                <div class="block-title">💵 Revenue Streams</div>
                <div class="block-content"><ul>{format_content(bmc.get('revenue_streams'))}</ul></div>
            </div>
        </div>
    </div>
</body>
</html>
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
    def create_financial_charts(self, financial_data: Dict[str, Any]) -> str:
        """Create financial projection charts"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=(
                "Revenue Projections",
                "Cost Structure",
                "Cumulative Profit",
                "Unit Economics"
            )
        )
        
        # Revenue chart
        revenue = financial_data.get("revenue_projections", {})
        if revenue.get("monthly"):
            fig.add_trace(
                go.Scatter(
                    y=revenue["monthly"],
                    mode='lines+markers',
                    name='Monthly Revenue',
                    line=dict(color='green')
                ),
                row=1, col=1
            )
        
        # Cost chart
        costs = financial_data.get("cost_structure", {})
        if costs.get("total_monthly_projections", {}).get("monthly"):
            fig.add_trace(
                go.Scatter(
                    y=costs["total_monthly_projections"]["monthly"], 
                    mode='lines+markers',
                    name='Monthly Costs',
                    line=dict(color='red')
                ),
                row=1, col=2
            )
        
        # Unit economics
        unit_econ = financial_data.get("unit_economics", {})
        if unit_econ:
            fig.add_trace(
                go.Bar(
                    x=['CAC', 'LTV', 'Monthly Revenue', 'Monthly Cost'],
                    y=[
                        unit_econ.get('cac', 0),
                        unit_econ.get('ltv', 0),
                        unit_econ.get('monthly_revenue_per_user', 0),
                        unit_econ.get('monthly_cost_per_user', 0)
                    ],
                    name='Unit Economics'
                ),
                row=2, col=2
            )
        
        fig.update_layout(height=800, showlegend=True, title_text="Financial Analysis")
        
        return fig.to_html()