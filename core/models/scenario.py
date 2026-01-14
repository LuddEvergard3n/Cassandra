from dataclasses import dataclass
from typing import Dict, Any


@dataclass(frozen=True)
class Scenario:
    name: str
    parameters: Dict[str, Any]

    def describe(self) -> str:
        lines = [f"Scenario: {self.name}"]
        for k, v in self.parameters.items():
            lines.append(f"- {k}: {v}")
        return "\n".join(lines)
