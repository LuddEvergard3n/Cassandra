from core.models.scenario import Scenario


class ScenarioValidator:
    def validate(self, scenario: Scenario) -> bool:
        if not scenario.name.strip():
            return False
        if not isinstance(scenario.parameters, dict):
            return False
        return True
