"""Local Sculta CLI adapter for the aiyo_preview v1.1 contract.

Sculta remains a separate GPL-licensed OS process. The only exchange is a
resolved request, a generated .sculta file, and validated PNG/GLB artifacts.
No Sculta package is imported or added to AIYO's Python/Node dependencies.
"""

import hashlib
import math
import os
from pathlib import Path
import re
import subprocess
import tempfile

from .contract import (ContractError, LEGACY_VERSION, failed_result,
                       validate_request, validate_result)
from .verify import verify_glb, verify_png


ADAPTER_VERSION = '1.1.0'
ENGINE_VERSION = '0.4.6'
VIEW_FLAGS = {'north-up': 'top', 'street-south': 'front', 'iso': 'iso'}
_DEFAULT_COLOR = (0.28, 0.52, 0.82)
_GROUND_COLOR = (0.85, 0.55, 0.25)


def _number(value) -> str:
    number = float(value)
    if not math.isfinite(number):
        raise ValueError('scene values must be finite')
    return format(number, '.17g')


def _signed_area(points) -> float:
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(points, points[1:] + points[:1])) / 2


def build_scene(request: dict, floor_colors=None) -> str:
    """Serialize canonical x-east/y-north/z-up floors without mutating them."""
    validate_request(request)
    colors = floor_colors or {}
    lines = [
        '# AIYO resolved preview geometry; metres; x-east, y-north, z-up',
        'units("m")',
        '',
    ]
    for index, floor in enumerate(request['floors']):
        points = [tuple(point) for point in floor['outline_m']]
        if _signed_area(points) < 0:
            points.reverse()
        coordinates = ', '.join(f'({_number(x)}, {_number(y)})' for x, y in points)
        z0 = floor['elevation_m']
        z1 = z0 + floor['height_m']
        color = colors.get(floor['id'], _GROUND_COLOR if floor['id'] == 'G' else _DEFAULT_COLOR)
        if (not isinstance(color, (tuple, list)) or len(color) != 3
                or any(type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1
                       for v in color)):
            raise ValueError('floor colors must contain three finite RGB values in [0, 1]')
        rgb = ', '.join(_number(v) for v in color)
        lines.append(
            f'floor_{index} = extrude2d([{coordinates}], {_number(z0)}, {_number(z1)}) '
            f'| mat("aiyo_floor_{index}", color=({rgb}), roughness=0.7)'
        )
    return '\n'.join(lines) + '\n'


def expected_glb_bounds(request: dict) -> tuple[list[float], list[float]]:
    """Return expected glTF bounds: (x_east, z_up, -y_north)."""
    xs = [point[0] for floor in request['floors'] for point in floor['outline_m']]
    ys = [point[1] for floor in request['floors'] for point in floor['outline_m']]
    z_min = min(floor['elevation_m'] for floor in request['floors'])
    z_max = max(floor['elevation_m'] + floor['height_m'] for floor in request['floors'])
    return [min(xs), z_min, -max(ys)], [max(xs), z_max, -min(ys)]


def _artifact(relative_path: str, view, fmt: str, payload: bytes) -> dict:
    return {
        'path': relative_path,
        'view': view,
        'format': fmt,
        'size_bytes': len(payload),
        'sha256': hashlib.sha256(payload).hexdigest(),
    }


class ScultaCliAdapter:
    """Render a request through an exact, locally installed Sculta CLI."""

    def __init__(self, command, output_root, *, timeout_s=30.0, size=512,
                 engine_version=ENGINE_VERSION, floor_colors=None):
        self.command = [str(command)] if isinstance(command, (str, os.PathLike)) else [str(v) for v in command]
        if not self.command:
            raise ValueError('a Sculta CLI command is required')
        self.output_root = Path(output_root)
        self.timeout_s = float(timeout_s)
        self.size = int(size)
        if not math.isfinite(self.timeout_s) or self.timeout_s <= 0 or self.size <= 0:
            raise ValueError('timeout and image size must be positive')
        self.engine_version = engine_version
        self.floor_colors = dict(floor_colors or {})

    @property
    def adapter_info(self):
        return {'name': 'aiyo-sculta-cli', 'version': ADAPTER_VERSION}

    def _engine_info(self, version=None):
        return {'name': 'sculta-3d', 'version': version or 'unknown'}

    def _failure(self, request, category, message, *, retryable=False, engine=None):
        return failed_result(request, category, retryable, message,
                             adapter=self.adapter_info,
                             engine=engine or {'name': 'unavailable', 'version': 'unknown'})

    def _run(self, arguments, cwd):
        return subprocess.run(
            [*self.command, *arguments], cwd=cwd, stdin=subprocess.DEVNULL,
            capture_output=True, text=True, timeout=self.timeout_s,
            check=False, shell=False,
        )

    def _check_version(self, cwd):
        completed = self._run(['--version'], cwd)
        match = re.fullmatch(r'\s*sculta\s+([A-Za-z0-9.+_-]+)\s*', completed.stdout or '')
        if completed.returncode != 0 or match is None:
            return None
        return match.group(1)

    def render(self, request: dict) -> dict:
        validate_request(request)
        if request['contract_version'] == LEGACY_VERSION:
            return self._failure(request, 'incompatible_version',
                                 'This adapter requires preview contract v1.1 or later')
        try:
            self.output_root.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(prefix='.sculta-', dir=self.output_root) as temporary:
                work = Path(temporary)
                version = self._check_version(work)
                if version != self.engine_version:
                    return self._failure(request, 'incompatible_version',
                                         'Sculta CLI version does not match the pinned engine',
                                         engine=self._engine_info(version))
                engine = self._engine_info(version)
                scene = work / 'scene.sculta'
                scene.write_text(build_scene(request, self.floor_colors), encoding='utf-8')
                prefix = f'{request["job_id"]}/{request["input_hash"]}'
                artifacts = []
                metadata = {
                    'axes_convention': 'gltf:right-handed,y-up',
                    'png_dimensions': {},
                    'validation_checks': {},
                }
                generated = []

                if 'glb' in request['formats']:
                    completed = self._run([
                        'eval', '--scene', '--unit', 'm', '--strict', '--out', 'model.glb', str(scene),
                    ], work)
                    if completed.returncode != 0:
                        return self._failure(request, 'adapter_error', 'Sculta GLB export failed', engine=engine)
                    model_path = work / 'model.glb'
                    if not model_path.is_file() or model_path.stat().st_size == 0:
                        return self._failure(request, 'empty_output', 'Sculta produced an empty GLB', engine=engine)
                    model_bytes = model_path.read_bytes()
                    try:
                        model_info = verify_glb(model_bytes)
                    except ValueError:
                        return self._failure(request, 'invalid_result', 'Sculta GLB failed decoding', engine=engine)
                    expected_min, expected_max = expected_glb_bounds(request)
                    actual = [*model_info['bounds_min'], *model_info['bounds_max']]
                    expected = [*expected_min, *expected_max]
                    if not all(math.isclose(a, e, rel_tol=1e-6, abs_tol=1e-6)
                               for a, e in zip(actual, expected)):
                        return self._failure(request, 'invalid_result',
                                             'Sculta GLB bounds do not match resolved geometry', engine=engine)
                    metadata['glb_bounds_m'] = {'min': model_info['bounds_min'], 'max': model_info['bounds_max']}
                    metadata['validation_checks'].update(glb_decode=True, glb_bounds=True)
                    artifacts.append(_artifact(f'{prefix}/model.glb', None, 'glb', model_bytes))
                    generated.append(model_path)

                for view in request['camera_views']:
                    if 'png' not in request['formats']:
                        continue
                    filename = f'{view}.png'
                    completed = self._run([
                        'render', '--scene', '--unit', 'm', '--strict', '--size', str(self.size),
                        '--view', VIEW_FLAGS[view], '--out', filename, str(scene),
                    ], work)
                    if completed.returncode != 0:
                        return self._failure(request, 'adapter_error', 'Sculta PNG render failed', engine=engine)
                    png_path = work / filename
                    if not png_path.is_file() or png_path.stat().st_size == 0:
                        return self._failure(request, 'empty_output', 'Sculta produced an empty PNG', engine=engine)
                    png_bytes = png_path.read_bytes()
                    try:
                        png_info = verify_png(png_bytes)
                    except ValueError:
                        return self._failure(request, 'invalid_result', 'Sculta PNG failed decoding', engine=engine)
                    if png_info['non_monochrome'] is not True:
                        return self._failure(request, 'invalid_result',
                                             'Sculta PNG is monochrome or cannot be pixel-validated', engine=engine)
                    metadata['png_dimensions'][view] = {
                        'width': png_info['width'], 'height': png_info['height'],
                    }
                    artifacts.append(_artifact(f'{prefix}/{filename}', view, 'png', png_bytes))
                    generated.append(png_path)

                if 'png' in request['formats']:
                    metadata['validation_checks'].update(png_decode=True, png_non_monochrome=True)
                result = {
                    'contract_version': request['contract_version'],
                    'job_id': request['job_id'],
                    'scenario_id': request['scenario_id'],
                    'input_hash': request['input_hash'],
                    'status': 'succeeded',
                    'artifacts': artifacts,
                    'error': None,
                    'adapter': self.adapter_info,
                    'engine': engine,
                    'metadata': metadata,
                }
                try:
                    validate_result(result, request)
                except ContractError:
                    return self._failure(request, 'invalid_result',
                                         'Sculta result failed contract validation', engine=engine)

                destination = self.output_root / request['job_id'] / request['input_hash']
                destination.mkdir(parents=True, exist_ok=True)
                for source in generated:
                    os.replace(source, destination / source.name)
                return result
        except FileNotFoundError:
            return self._failure(request, 'missing_tool', 'Sculta CLI is unavailable')
        except subprocess.TimeoutExpired:
            return self._failure(request, 'timeout', 'Sculta CLI timed out', retryable=True)
        except (OSError, ValueError):
            return self._failure(request, 'adapter_error', 'Sculta adapter could not complete the preview')
