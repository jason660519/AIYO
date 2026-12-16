from copy import deepcopy
from dataclasses import dataclass

from .contract import ContractError, RenderPreview, failed_result, make_request, validate_result
from .domain import Calculations, Model, calculate


@dataclass(frozen=True)
class PreviewOutcome:
    calculations: Calculations
    attempt: dict
    retained_preview: dict | None
    required_preview_complete: bool

    @property
    def retained_artifacts(self):
        return tuple(deepcopy(self.retained_preview['artifacts'])) if self.retained_preview else ()


def generate_preview(model: Model, job_id: str, scenario_id: str,
                     renderer: RenderPreview, previous: PreviewOutcome | None = None) -> PreviewOutcome:
    calculations = calculate(model)
    request = make_request(model, job_id, scenario_id)
    try:
        result = renderer.render(deepcopy(request))
    except FileNotFoundError:
        result = failed_result(request, 'missing_tool', False, 'Preview tool is unavailable')
    except TimeoutError:
        result = failed_result(request, 'timeout', True, 'Preview timed out')
    except Exception:
        # External failures must not discard completed calculations or expose tool internals.
        result = failed_result(request, 'adapter_error', False, 'Preview adapter failed')
    try:
        validate_result(result, request)
    except ContractError:
        result = failed_result(request, 'invalid_result', False, 'Preview result failed validation')
    complete = result['status'] == 'succeeded'
    retained = deepcopy(result if complete else previous.retained_preview if previous else None)
    return PreviewOutcome(calculations, deepcopy(result), retained, complete)
