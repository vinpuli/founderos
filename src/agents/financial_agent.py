# ============================================================================
# FILE: src/agents/financial_agent.py
# ============================================================================
"""
Financial Agent - Creates financial models and projections
"""
from src.agents.base_agent import BaseAgent
from src.models.state import PipelineState
from typing import Dict, Any
import numpy as np
import json

class FinancialAgent(BaseAgent):
    """Performs financial modeling and projections"""
    
    def create_prompt(self, state: PipelineState) -> str:
        """No prompt needed - deterministic calculations"""
        return ""
    
    def _deterministic_process(self, state: PipelineState) -> str:
        """Perform financial calculations"""
        financial_model = self._build_financial_model(state)
        return json.dumps(financial_model)
    
    def parse_response(self, response: str, state: PipelineState) -> Dict[str, Any]:
        """Parse financial model"""
        if response:
            try:
                financial_model = json.loads(response)
            except:
                financial_model = self._build_financial_model(state)
        else:
            financial_model = self._build_financial_model(state)
        
        return {
            "cost_structure": financial_model.get("cost_structure"),
            "revenue_projections": financial_model.get("revenue_projections"),
            "unit_economics": financial_model.get("unit_economics"),
            "break_even_analysis": financial_model.get("break_even"),
            "financial_scenarios": financial_model.get("scenarios"),
            "current_stage": "financial_modeling_complete"
        }
    
    def _build_financial_model(self, state: PipelineState) -> Dict:
        """Build comprehensive financial model"""
        
        # Get inputs from state
        demand_forecast = state.get("demand_forecast", {})
        wtp = state.get("willingness_to_pay", {})
        
        # Estimate pricing from willingness to pay
        if wtp:
            avg_wtp = np.mean([
                segment.get("mean", 50) 
                for segment in wtp.values()
            ])
        else:
            avg_wtp = 50
        
        # Price at 80% of willingness to pay (standard pricing strategy)
        price = avg_wtp * 0.8
        
        # Cost structure assumptions
        fixed_costs_monthly = {
            "team_salaries": 30000,
            "office_rent": 5000,
            "software_tools": 2000,
            "marketing_base": 10000,
            "legal_accounting": 2000,
            "other_fixed": 3000
        }
        
        variable_costs_per_user = {
            "hosting_infrastructure": 2.0,
            "customer_support": 1.0,
            "transaction_fees": price * 0.03,
            "delivery_fulfillment": 1.5,
            "other_variable": 0.5
        }
        
        # Get user projections (new adoptions per month)
        new_users = demand_forecast.get("monthly_users", [])
        
        if not new_users:
            # Generate default forecast if none available
            new_users = [int(100 * (1.15 ** i)) for i in range(36)]
        
        # Ensure we have 36 months
        if len(new_users) < 36:
            # Extend with growth rate
            growth_rate = 1.05
            last_value = new_users[-1] if new_users else 100
            while len(new_users) < 36:
                last_value = int(last_value * growth_rate)
                new_users.append(last_value)
        
        # Calculate active users with churn
        # active_users[t] = active_users[t-1] * (1-churn) + new_users[t]
        churn_rate = 0.05  # 5% monthly churn
        active_users = []
        current_active = 0
        for i in range(36):
            current_active = int(current_active * (1 - churn_rate) + new_users[i])
            active_users.append(current_active)
        
        # Revenue projections based on active cumulative users
        revenue_projections = self._calculate_revenue( 
            active_users[:36],
            price
        )
        
        # Cost projections
        cost_projections = self._calculate_costs(
            active_users[:36],
            fixed_costs_monthly,
            variable_costs_per_user
        )
        
        # Unit economics
        cac = 50  # Customer acquisition cost estimate
        churn_rate = 0.05  # 5% monthly churn
        avg_lifetime_months = 1 / churn_rate if churn_rate > 0 else 12
        ltv = price * avg_lifetime_months * 0.7  # 70% gross margin assumption
        
        total_variable_per_user = sum(variable_costs_per_user.values())
        gross_margin = (price - total_variable_per_user) / price if price > 0 else 0
        
        unit_economics = {
            "cac": cac,
            "ltv": ltv,
            "ltv_cac_ratio": ltv / cac if cac > 0 else 0,
            "monthly_revenue_per_user": price,
            "monthly_cost_per_user": total_variable_per_user,
            "gross_margin": gross_margin,
            "contribution_margin": price - total_variable_per_user,
            "payback_period_months": cac / (price - total_variable_per_user) if (price - total_variable_per_user) > 0 else 999
        }
        
        # Break-even analysis
        break_even = self._calculate_break_even(
            fixed_costs_monthly,
            price,
            variable_costs_per_user,
            revenue_projections,
            cost_projections
        )
        
        # Scenarios
        scenarios = self._create_scenarios(
            new_users[:36], # Pass new users to recalculate active users per scenario
            price,
            fixed_costs_monthly,
            variable_costs_per_user,
            churn_rate
        )
        
        return {
            "cost_structure": {
                "fixed_monthly": fixed_costs_monthly,
                "variable_per_user": variable_costs_per_user,
                "total_fixed_monthly": sum(fixed_costs_monthly.values()),
                "total_variable_per_user": total_variable_per_user,
                "total_monthly_projections": cost_projections
            },
            "revenue_projections": revenue_projections,
            "unit_economics": unit_economics,
            "break_even": break_even,
            "scenarios": scenarios,
            "assumptions": {
                "pricing": price,
                "cac": cac,
                "churn_rate": churn_rate,
                "avg_lifetime_months": avg_lifetime_months
            }
        }
    
    def _calculate_revenue(self, monthly_users: list, price: float) -> Dict:
        """Calculate revenue projections"""
        monthly_revenue = [users * price for users in monthly_users]
        cumulative_revenue = np.cumsum(monthly_revenue).tolist()
        
        return {
            "monthly": monthly_revenue,
            "cumulative": cumulative_revenue,
            "year_1": sum(monthly_revenue[:12]) if len(monthly_revenue) >= 12 else sum(monthly_revenue),
            "year_2": sum(monthly_revenue[12:24]) if len(monthly_revenue) >= 24 else 0,
            "year_3": sum(monthly_revenue[24:36]) if len(monthly_revenue) >= 36 else 0,
            "total_3_years": sum(monthly_revenue[:36]) if len(monthly_revenue) >= 36 else sum(monthly_revenue)
        }
    
    def _calculate_costs(
        self,
        monthly_users: list,
        fixed_costs: Dict,
        variable_costs: Dict
    ) -> Dict:
        """Calculate cost projections"""
        total_fixed = sum(fixed_costs.values())
        total_variable_per_user = sum(variable_costs.values())
        
        monthly_costs = [
            total_fixed + (users * total_variable_per_user)
            for users in monthly_users
        ]
        
        cumulative_costs = np.cumsum(monthly_costs).tolist()
        
        return {
            "monthly": monthly_costs,
            "cumulative": cumulative_costs,
            "year_1": sum(monthly_costs[:12]) if len(monthly_costs) >= 12 else sum(monthly_costs),
            "year_2": sum(monthly_costs[12:24]) if len(monthly_costs) >= 24 else 0,
            "year_3": sum(monthly_costs[24:36]) if len(monthly_costs) >= 36 else 0
        }
    
    def _calculate_break_even(
        self,
        fixed_costs: Dict,
        price: float,
        variable_costs: Dict,
        revenue: Dict,
        costs: Dict
    ) -> Dict:
        """Calculate break-even point"""
        total_fixed = sum(fixed_costs.values())
        total_variable = sum(variable_costs.values())
        contribution_margin = price - total_variable
        
        if contribution_margin <= 0:
            break_even_users = None
            break_even_month = None
        else:
            # Break-even units per month
            break_even_users = total_fixed / contribution_margin
            
            # Find month when cumulative profit becomes positive
            monthly_revenue = revenue.get("monthly", [])
            monthly_costs = costs.get("monthly", [])
            
            break_even_month = None
            cumulative_profit = 0
            
            for month, (rev, cost) in enumerate(zip(monthly_revenue, monthly_costs)):
                cumulative_profit += (rev - cost)
                if cumulative_profit >= 0:
                    break_even_month = month + 1
                    break
        
        return {
            "break_even_users_monthly": break_even_users,
            "break_even_month": break_even_month,
            "contribution_margin": contribution_margin,
            "contribution_margin_ratio": contribution_margin / price if price > 0 else 0,
            "fixed_costs_monthly": total_fixed
        }
    
    def _create_scenarios(
        self,
        new_users: list,
        price: float,
        fixed_costs: Dict,
        variable_costs: Dict,
        churn_rate: float
    ) -> Dict:
        """Create conservative, base, and optimistic scenarios"""
        scenarios = {}
        
        scenario_configs = [
            ("conservative", 0.7, 0.9, churn_rate * 1.5),  # 70% users, 90% price, 150% churn
            ("base", 1.0, 1.0, churn_rate),                # 100% users, 100% price, 100% churn
            ("optimistic", 1.3, 1.1, churn_rate * 0.7)     # 130% users, 110% price, 70% churn
        ]
        
        for scenario_name, user_factor, price_factor, scenario_churn in scenario_configs:
            adjusted_new_users = [int(u * user_factor) for u in new_users]
            adjusted_price = price * price_factor
            
            # Recalculate active users for this scenario
            active_users = []
            current_active = 0
            for i in range(len(adjusted_new_users)):
                current_active = int(current_active * (1 - scenario_churn) + adjusted_new_users[i])
                active_users.append(current_active)
            
            revenue = self._calculate_revenue(active_users, adjusted_price)
            costs = self._calculate_costs(active_users, fixed_costs, variable_costs)
            
            # Calculate profit
            monthly_profit = [
                r - c 
                for r, c in zip(revenue["monthly"], costs["monthly"])
            ]
            cumulative_profit = np.cumsum(monthly_profit).tolist()
            
            scenarios[scenario_name] = {
                "active_users": active_users,
                "revenue": revenue,
                "costs": costs,
                "monthly_profit": monthly_profit,
                "cumulative_profit": cumulative_profit,
                "profit_year_1": sum(monthly_profit[:12]) if len(monthly_profit) >= 12 else sum(monthly_profit),
                "profit_year_2": sum(monthly_profit[12:24]) if len(monthly_profit) >= 24 else 0,
                "profit_year_3": sum(monthly_profit[24:36]) if len(monthly_profit) >= 36 else 0,
                "total_profit_3_years": sum(monthly_profit[:36]) if len(monthly_profit) >= 36 else sum(monthly_profit)
            }
        
        return scenarios