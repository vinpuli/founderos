# main.py
"""
Main entry point for the Idea-to-BMC Pipeline
"""
import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
from config.settings import settings
from src.pipeline.executor import PipelineExecutor
from src.utils.visualization import BMCVisualizer

# Configure logging
def setup_logging(log_level: str = "INFO"):
    """Configure logging for the application"""
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Create logs directory
    settings.LOGS_DIR.mkdir(parents=True, exist_ok=True)
    
    # File handler
    log_file = settings.LOGS_DIR / f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    file_handler = logging.FileHandler(log_file, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(log_format))
    
    # Console handler
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except (AttributeError, Exception):
        pass
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level))
    console_handler.setFormatter(logging.Formatter(log_format))
    
    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
    
    return log_file


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description="Generate Business Model Canvas from business idea"
    )
    parser.add_argument(
        "--idea",
        type=str,
        help="Business idea text (or use --file)"
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to file containing business idea"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path for results (default: auto-generated)"
    )
    parser.add_argument(
        "--visualize",
        action="store_true",
        help="Generate BMC visualization"
    )
    parser.add_argument(
        "--log-level",
        type=str,
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level"
    )
    
    args = parser.parse_args()
    
    # Setup logging
    log_file = setup_logging(args.log_level)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 80)
    logger.info("Business Model Canvas Generation Pipeline")
    logger.info("=" * 80)
    logger.info(f"Log file: {log_file}")
    
    # Get idea text
    if args.idea:
        idea_text = args.idea
    elif args.file:
        try:
            with open(args.file, 'r') as f:
                idea_text = f.read()
        except Exception as e:
            logger.error(f"Failed to read idea file: {e}")
            sys.exit(1)
    else:
        logger.error("Please provide either --idea or --file")
        parser.print_help()
        sys.exit(1)
    
    logger.info(f"Idea: {idea_text[:200]}...")
    
    # Execute pipeline
    try:
        executor = PipelineExecutor()
        final_state = executor.execute(idea_text)
        
        # Determine output path
        if args.output:
            output_path = Path(args.output)
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = settings.OUTPUT_DIR / f"bmc_{timestamp}.json"
        
        # Save results
        executor.save_results(final_state, str(output_path))
        
        # Generate visualization if requested
        if args.visualize:
            try:
                visualizer = BMCVisualizer()
                viz_path = output_path.with_suffix('.html')
                visualizer.create_bmc_visualization(
                    final_state.get("final_bmc", {}),
                    str(viz_path)
                )
                logger.info(f"Visualization saved to {viz_path}")
            except Exception as e:
                logger.error(f"Failed to create visualization: {e}")
        
        # Print summary
        print("\n" + "=" * 80)
        print("PIPELINE SUMMARY")
        print("=" * 80)
        quality_score = final_state.get('quality_score')
        if quality_score is None:
            quality_score = 0.0
        print(f"Quality Score: {quality_score:.1f}/100")
        print(f"Processing Time: {final_state.get('processing_time', 0):.2f}s")
        print(f"Iterations: {final_state.get('iteration_count', 0)}")
        print(f"Output: {output_path}")
        
        if final_state.get("errors"):
            print(f"\nErrors: {len(final_state['errors'])}")
            for error in final_state["errors"]:
                try:
                    print(f"  - {error}")
                except UnicodeEncodeError:
                    print(f"  - {error.encode('ascii', 'replace').decode('ascii')}")
        
        if final_state.get("recommendations"):
            print(f"\nRecommendations:")
            for rec in final_state["recommendations"][:5]:
                try:
                    print(f"  - {rec}")
                except UnicodeEncodeError:
                    print(f"  - {rec.encode('ascii', 'replace').decode('ascii')}")
        
        print("=" * 80)
        
        logger.info("Pipeline completed successfully")
        
    except Exception as e:
        logger.error(f"Pipeline failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()


# src/utils/visualization.py
"""
Visualization utilities for BMC and results
"""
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
        """
        Create an interactive HTML visualization of the BMC
        
        Args:
            bmc: Business Model Canvas dictionary
            output_path: Path to save HTML file
        """
        # Create figure with custom layout
        fig = go.Figure()
        
        # Define BMC layout positions
        positions = {
            "key_partnerships": (0, 0, 2, 4),  # x, y, width, height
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
            # Get data
            data = bmc.get(component, [])
            
            # Format text
            if isinstance(data, list):
                text = "<br>".join([
                    f"• {item.get('name', item.get('type', str(item)))}"
                    if isinstance(item, dict) else f"• {item}"
                    for item in data[:5]  # Limit to 5 items
                ])
            else:
                text = str(data)
            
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
        """
        Create financial projection charts
        
        Args:
            financial_data: Financial projections data
            
        Returns:
            HTML string with charts
        """
        # Create subplots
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
        
        # Cumulative profit
        if revenue.get("monthly") and costs.get("total_monthly_projections", {}).get("monthly"):
            monthly_profit = [
                r - c 
                for r, c in zip(revenue["monthly"], costs["total_monthly_projections"]["monthly"])
            ]
            cumulative_profit = []
            total = 0
            for p in monthly_profit:
                total += p
                cumulative_profit.append(total)
            
            fig.add_trace(
                go.Scatter(
                    y=cumulative_profit,
                    mode='lines',
                    name='Cumulative Profit',
                    fill='tozeroy',
                    line=dict(color='blue')
                ),
                row=2, col=1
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