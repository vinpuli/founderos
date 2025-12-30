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
        """Create an interactive HTML visualization of the BMC"""
        fig = go.Figure()
        
        # Define BMC layout positions
        positions = {
            "key_partnerships": (0, 0, 2, 4),
            "key_activities": (2, 0, 2, 2),
            "key_resources": (2, 2, 2, 2),
            "value_propositions": (4, 0, 2, 4),
            "customer_relationships": (6, 0, 2, 2),
            "channels": (6, 2, 2, 2),
            "customer_segments": (8, 0, 2, 4),
            "cost_structure": (0, 4, 4, 2),
            "revenue_streams": (4, 4, 4, 2)
        }
        
        # Add rectangles for each BMC component
        for component, (x, y, w, h) in positions.items():
            data = bmc.get(component, [])
            
            # Format text
            if isinstance(data, list):
                text = "<br>".join([
                    f"• {item.get('name', item.get('type', str(item)))}"
                    if isinstance(item, dict) else f"• {item}"
                    for item in data[:5]
                ])
            else:
                text = str(data)[:200] if data else "TBD"
            
            # Add shape
            fig.add_shape(
                type="rect",
                x0=x, y0=y, x1=x+w, y1=y+h,
                line=dict(color="black", width=2),
                fillcolor=self.colors.get(component.split("_")[0], "#FFFFFF")
            )
            
            # Add title
            fig.add_annotation(
                x=x + w/2,
                y=y + h - 0.2,
                text=f"<b>{component.replace('_', ' ').title()}</b>",
                showarrow=False,
                font=dict(size=10, color="black")
            )
            
            # Add content
            fig.add_annotation(
                x=x + w/2,
                y=y + h/2,
                text=text[:200] if text else "TBD",
                showarrow=False,
                font=dict(size=8),
                align="left"
            )
        
        # Update layout
        fig.update_layout(
            title="Business Model Canvas",
            xaxis=dict(range=[0, 10], showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(range=[0, 6], showgrid=False, zeroline=False, showticklabels=False),
            height=800,
            width=1200,
            showlegend=False,
            plot_bgcolor="white"
        )
        
        # Save to HTML
        fig.write_html(output_path)
    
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