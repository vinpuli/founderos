# src/utils/output_saver.py
"""
Utility for saving pipeline stage outputs in different formats
"""
import yaml
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from config.settings import settings
import logging

logger = logging.getLogger(__name__)

class OutputSaver:
    """Handles saving stage outputs to disk"""
    
    def __init__(self, output_dir: Path = None):
        self.output_dir = output_dir or settings.STAGES_OUTPUT_DIR
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def save_stage_output(self, stage_name: str, data: Dict[str, Any], formats: List[str] = None):
        """
        Save stage data to files
        
        Args:
            stage_name: Name of the stage (e.g., 'idea_analyzer')
            data: Dictionary containing stage output
            formats: List of formats to save ('md', 'yaml', 'json')
        """
        if not settings.SAVE_STAGES_OUTPUT:
            return
            
        formats = formats or settings.STAGES_OUTPUT_FORMAT
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{stage_name}_{timestamp}"
        
        for fmt in formats:
            fmt = fmt.strip().lower()
            try:
                if fmt == 'md':
                    self._save_as_markdown(base_filename, stage_name, data)
                elif fmt == 'yaml' or fmt == 'yml':
                    self._save_as_yaml(base_filename, data)
                elif fmt == 'json':
                    self._save_as_json(base_filename, data)
            except Exception as e:
                logger.error(f"Failed to save stage output for {stage_name} in {fmt} format: {e}")

    def _save_as_markdown(self, filename: str, stage_name: str, data: Dict[str, Any]):
        """Save data as a readable Markdown file"""
        path = self.output_dir / f"{filename}.md"
        
        content = [f"# Stage Output: {stage_name}\n"]
        content.append(f"**Generated at:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        content.append("## Data Summary\n")
        for key, value in data.items():
            if key == "current_stage":
                continue
                
            content.append(f"### {key.replace('_', ' ').title()}\n")
            
            if isinstance(value, (dict, list)):
                content.append("```yaml\n")
                content.append(yaml.dump(value, sort_keys=False, allow_unicode=True))
                content.append("```\n")
            else:
                content.append(f"{value}\n")
            content.append("\n")
            
        with open(path, 'w', encoding='utf-8') as f:
            f.writelines(content)
            
    def _save_as_yaml(self, filename: str, data: Dict[str, Any]):
        """Save data as a YAML file"""
        path = self.output_dir / f"{filename}.yaml"
        with open(path, 'w', encoding='utf-8') as f:
            yaml.dump(data, f, sort_keys=False, allow_unicode=True)
            
    def _save_as_json(self, filename: str, data: Dict[str, Any]):
        """Save data as a JSON file"""
        path = self.output_dir / f"{filename}.json"
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

output_saver = OutputSaver()
