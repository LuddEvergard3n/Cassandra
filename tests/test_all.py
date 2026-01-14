"""
Testes integrados - Todos os componentes
"""

from core.models.scenario import Scenario
from core.validation.validator import ScenarioValidator
from core.engines.evaluator import ScenarioEvaluator
from services.analysis_service import AnalysisService
from services.comparison_service import ComparisonService
from core.validation.custom_validators import (
    CustomValidator,
    ValidationRule,
    min_parameters_rule,
    required_parameters_rule
)


class TestScenario:
    """Testes do modelo Scenario"""
    
    def test_scenario_creation(self):
        scenario = Scenario(name="Test", parameters={"x": 1})
        assert scenario.name == "Test"
        assert scenario.parameters == {"x": 1}
    
    def test_scenario_immutability(self):
        scenario = Scenario(name="Test", parameters={})
        try:
            scenario.name = "New"
            assert False, "Deveria falhar (imutável)"
        except:
            pass  # Esperado
    
    def test_scenario_describe(self):
        scenario = Scenario(name="Test", parameters={"a": 1})
        description = scenario.describe()
        assert "Test" in description
        assert "a" in description


class TestScenarioValidator:
    """Testes do ScenarioValidator"""
    
    def test_valid_scenario(self):
        validator = ScenarioValidator()
        scenario = Scenario(name="Valid", parameters={"a": 1})
        assert validator.validate(scenario) is True
    
    def test_empty_name(self):
        validator = ScenarioValidator()
        scenario = Scenario(name="", parameters={"a": 1})
        assert validator.validate(scenario) is False
    
    def test_whitespace_name(self):
        validator = ScenarioValidator()
        scenario = Scenario(name="   ", parameters={"a": 1})
        assert validator.validate(scenario) is False


class TestScenarioEvaluator:
    """Testes do ScenarioEvaluator"""
    
    def test_evaluate_with_parameters(self):
        evaluator = ScenarioEvaluator()
        scenario = Scenario(name="Test", parameters={"a": 1, "b": 2})
        result = evaluator.evaluate(scenario)
        
        assert result["scenario"] == "Test"
        assert result["metrics"]["parameter_count"] == 2
        assert result["status"] == "valid"
    
    def test_evaluate_empty(self):
        evaluator = ScenarioEvaluator()
        scenario = Scenario(name="Empty", parameters={})
        result = evaluator.evaluate(scenario)
        
        assert result["metrics"]["parameter_count"] == 0
        assert result["status"] == "empty"
    
    def test_completeness_score(self):
        evaluator = ScenarioEvaluator()
        scenario = Scenario(name="Test", parameters={"a": 1, "b": 2})
        result = evaluator.evaluate(scenario)
        
        assert "completeness_score" in result["metrics"]
        assert result["metrics"]["completeness_score"] == 1.0
    
    def test_incomplete_scenario(self):
        evaluator = ScenarioEvaluator()
        scenario = Scenario(name="Test", parameters={"a": 1, "b": ""})
        result = evaluator.evaluate(scenario)
        
        assert result["status"] == "incomplete"
        assert "b" in result["metrics"]["empty_values"]


class TestAnalysisService:
    """Testes do AnalysisService"""
    
    def test_analyze_valid(self):
        service = AnalysisService(enable_cache=False, enable_storage=False)
        scenario = Scenario(name="Test", parameters={"x": 1})
        result = service.analyze(scenario)
        
        assert "error" not in result
        assert result["scenario"] == "Test"
    
    def test_analyze_invalid(self):
        service = AnalysisService(enable_cache=False, enable_storage=False)
        scenario = Scenario(name="", parameters={"x": 1})
        result = service.analyze(scenario)
        
        assert "error" in result
    
    def test_cache_functionality(self):
        service = AnalysisService(enable_cache=True, enable_storage=False)
        scenario = Scenario(name="Test", parameters={"a": 1})
        
        result1 = service.analyze(scenario)
        assert result1["from_cache"] is False
        
        result2 = service.analyze(scenario)
        assert result2["from_cache"] is True


class TestComparisonService:
    """Testes do ComparisonService"""
    
    def test_compare_scenarios(self):
        service = ComparisonService()
        
        scenario_a = Scenario(name="A", parameters={"x": 1, "y": 2})
        scenario_b = Scenario(name="B", parameters={"y": 2, "z": 3})
        
        result = service.compare(scenario_a, scenario_b)
        
        assert "parameter_analysis" in result
        assert "value_differences" in result
        assert "structural_similarity" in result
    
    def test_common_parameters(self):
        service = ComparisonService()
        
        scenario_a = Scenario(name="A", parameters={"x": 1, "y": 2})
        scenario_b = Scenario(name="B", parameters={"y": 2, "z": 3})
        
        result = service.compare(scenario_a, scenario_b)
        common = result["parameter_analysis"]["common_parameters"]
        
        assert "y" in common
    
    def test_identical_scenarios(self):
        service = ComparisonService()
        
        scenario1 = Scenario(name="Test", parameters={"a": 1})
        scenario2 = Scenario(name="Test", parameters={"a": 1})
        
        result = service.compare(scenario1, scenario2)
        
        assert result["structural_similarity"] == 1.0


class TestCustomValidators:
    """Testes dos validadores customizáveis"""
    
    def test_validation_rule(self):
        rule = ValidationRule(
            name="test",
            validator=lambda s: True,
            message="Test"
        )
        
        scenario = Scenario(name="Test", parameters={})
        is_valid, message = rule.validate(scenario)
        
        assert is_valid is True
    
    def test_custom_validator(self):
        validator = CustomValidator()
        rule = ValidationRule("test", lambda s: True, "msg")
        validator.add_rule(rule)
        
        assert validator.get_rule_count() == 1
    
    def test_min_parameters_rule(self):
        rule = min_parameters_rule(2)
        
        valid = Scenario(name="Valid", parameters={"a": 1, "b": 2})
        invalid = Scenario(name="Invalid", parameters={"a": 1})
        
        assert rule.validate(valid)[0] is True
        assert rule.validate(invalid)[0] is False
    
    def test_required_parameters_rule(self):
        rule = required_parameters_rule(["x", "y"])
        
        valid = Scenario(name="Valid", parameters={"x": 1, "y": 2, "z": 3})
        invalid = Scenario(name="Invalid", parameters={"x": 1})
        
        assert rule.validate(valid)[0] is True
        assert rule.validate(invalid)[0] is False
