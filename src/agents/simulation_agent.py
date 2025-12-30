# ============================================================================
# FILE: src/agents/simulation_agent.py
# ============================================================================
"""
Simulation Agent - Runs market simulations and demand forecasting
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from src.utils.prompt_templates import PromptTemplates
from typing import Dict, Any
import numpy as np
from scipy.stats import norm
import json

class SimulationAgent(BaseAgent):
    """Simulates market dynamics and demand"""
    
    def create_prompt(self, state: PipelineState) -> str:
        """Create prompt for simulation parameters"""
        if self.llm:
            # Use small LLM to generate realistic parameters
            return PromptTemplates.SIMULATION_PARAMS.format(
                business_model=str(state.get("mvp_recommendations", {})),
                market_data=str(state.get("market_analysis", {})),
                segments=str(state.get("personas", []))
            )
        return ""
    
    def _deterministic_process(self, state: PipelineState) -> str:
        """Run simulations without LLM"""
        # Generate default parameters and run simulation
        params = self._generate_default_params(state)
        results = self._run_simulations(params, state)
        return json.dumps(results)
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse simulation parameters and run simulations"""
        
        if response:
            try:
                params = self.extract_json_from_response(response)
            except:
                params = self._generate_default_params(state)
        else:
            params = self._generate_default_params(state)
        
        # Run actual simulations
        simulation_results = self._run_simulations(params, state)
        
        return {
            "simulation_results": simulation_results,
            "demand_forecast": simulation_results.get("demand_forecast"),
            "willingness_to_pay": simulation_results.get("willingness_to_pay"),
            "adoption_scenarios": simulation_results.get("adoption_scenarios"),
            "current_stage": "simulation_complete"
        }
    
    def _generate_default_params(self, state: PipelineState) -> Dict:
        """Generate default simulation parameters"""
        num_personas = len(state.get("personas", []))
        if num_personas == 0:
            num_personas = 3  # Default to 3 segments
        
        return {
            "market_size": 1000000,
            "segments": [
                {
                    "name": f"Segment {i+1}", 
                    "size": 1000000 // num_personas,
                    "adoption_rate": 0.05 + i * 0.02,
                    "wtp_mean": 50 + i * 20,
                    "wtp_std": 15
                }
                for i in range(num_personas)
            ],
            "diffusion": {
                "p": 0.03,  # Innovation coefficient
                "q": 0.38   # Imitation coefficient
            }
        }
    
    def _run_simulations(self, params: Dict, state: PipelineState) -> Dict:
        """Run Monte Carlo simulations"""
        
        # Extract market size from analysis if available, otherwise from params or default
        market_analysis = state.get("market_analysis", {})
        market_size = 1000000 # default
        
        if market_analysis:
            # Check market_size dict in analysis
            ms_data = market_analysis.get("market_size", {})
            if isinstance(ms_data, dict):
                # Try to find a numeric value in TAM or SAM
                for k in ["SAM_USD_Billion", "TAM_USD_Billion", "SAM", "TAM"]:
                    val = ms_data.get(k)
                    if isinstance(val, (int, float)):
                        # If in billions, convert to units (assuming $10/user/mo average for scaling)
                        market_size = int(val * 1000000) if "Billion" in k else int(val)
                        break

        # Map LLM keys to internal keys
        diffusion_params = params.get("diffusion") or params.get("demand_parameters") or {}
        
        # Bass diffusion model simulation
        adoption_curve = self._bass_diffusion_model(
            diffusion_params,
            params.get("market_size", market_size),
            periods=36  # 3 years monthly
        )
        
        # Willingness to pay simulation
        wtp_results = self._simulate_willingness_to_pay(params.get("segments", []))
        
        # Demand forecast
        demand_forecast = self._forecast_demand(adoption_curve, params)
        
        return {
            "demand_forecast": demand_forecast,
            "willingness_to_pay": wtp_results,
            "adoption_scenarios": {
                "conservative": self._adjust_forecast(demand_forecast, 0.7),
                "base": demand_forecast,
                "optimistic": self._adjust_forecast(demand_forecast, 1.3)
            },
            "adoption_curve": adoption_curve.tolist(),
            "simulation_params": params
        }
    
    def _bass_diffusion_model(
        self,
        params: Dict,
        market_size: int,
        periods: int
    ) -> np.ndarray:
        """
        Bass diffusion model for adoption curve
        
        Args:
            params: Dictionary with p (innovation) and q (imitation) coefficients
            market_size: Total addressable market
            periods: Number of time periods
            
        Returns:
            Array of cumulative adoptions over time
        """
        p = params.get("p", 0.03)
        q = params.get("q", 0.38)
        
        adoptions = np.zeros(periods)
        cumulative = 0
        
        for t in range(periods):
            if t == 0:
                adoptions[t] = p * market_size
            else:
                # Bass model: f(t) = (p + q*F(t-1)/m) * (m - F(t-1))
                adoptions[t] = (p + q * cumulative / market_size) * (market_size - cumulative)
            
            cumulative += adoptions[t]
            adoptions[t] = cumulative
        
        return adoptions
    
    def _simulate_willingness_to_pay(self, segments: list) -> Dict:
        """Simulate willingness to pay for each segment"""
        wtp_results = {}
        
        for segment in segments:
            mean = segment.get("wtp_mean", 50)
            std = segment.get("wtp_std", 15)
            
            # Generate distribution
            samples = np.random.normal(mean, std, 1000)
            samples = np.maximum(samples, 0)  # No negative prices
            
            wtp_results[segment.get("name", "Unknown")] = {
                "mean": float(mean),
                "median": float(np.median(samples)),
                "p25": float(np.percentile(samples, 25)),
                "p75": float(np.percentile(samples, 75)),
                "p90": float(np.percentile(samples, 90)),
                "std": float(std),
                "min": float(np.min(samples)),
                "max": float(np.max(samples))
            }
        
        return wtp_results
    
    def _forecast_demand(self, adoption_curve: np.ndarray, params: Dict) -> Dict:
        """Create demand forecast from adoption curve"""
        monthly_adoptions = np.diff(np.concatenate([[0], adoption_curve]))
        
        return {
            "monthly_users": monthly_adoptions.tolist(),
            "cumulative_users": adoption_curve.tolist(),
            "peak_month": int(np.argmax(monthly_adoptions)),
            "peak_users": int(np.max(monthly_adoptions)),
            "total_users_year_1": int(adoption_curve[11]) if len(adoption_curve) > 11 else int(adoption_curve[-1]),
            "total_users_year_2": int(adoption_curve[23]) if len(adoption_curve) > 23 else int(adoption_curve[-1]),
            "total_users_year_3": int(adoption_curve[35]) if len(adoption_curve) > 35 else int(adoption_curve[-1])
        }
    
    def _adjust_forecast(self, forecast: Dict, factor: float) -> Dict:
        """Adjust forecast by a factor for scenarios"""
        return {
            "monthly_users": [int(u * factor) for u in forecast.get("monthly_users", [])],
            "cumulative_users": [int(u * factor) for u in forecast.get("cumulative_users", [])],
            "peak_month": forecast.get("peak_month"),
            "peak_users": int(forecast.get("peak_users", 0) * factor)
        }
