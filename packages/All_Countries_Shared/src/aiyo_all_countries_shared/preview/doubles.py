import hashlib

from .contract import failed_result, validate_request


class SuccessDouble:
    """Manifest-only double; these entries are not decoded/rendered image files."""

    def render(self, request):
        validate_request(request)
        artifacts = []

        def add(path, view, fmt):
            payload = f'mock:{request["input_hash"]}:{view}:{fmt}'.encode()
            artifacts.append(dict(path=path, view=view, format=fmt,
                                  size_bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest()))

        if request['contract_version'] != '1.0.0':
            for view in request['camera_views']:
                if 'png' in request['formats']:
                    add(f'mock/{view}.png', view, 'png')
            if 'glb' in request['formats']:
                add('mock/model.glb', None, 'glb')
        else:
            for view in request['camera_views']:
                for fmt in request['formats']:
                    add(f'mock/{view}.{fmt}', view, fmt)
        return dict(contract_version=request['contract_version'], job_id=request['job_id'],
                    scenario_id=request['scenario_id'], input_hash=request['input_hash'],
                    status='succeeded', error=None, artifacts=artifacts,
                    adapter=dict(name='success-double', version='1.0.0'),
                    engine=dict(name='mock-no-renderer', version='1.0.0'))


class FailureDouble:
    def __init__(self, category='timeout'):
        self.category = category

    def render(self, request):
        validate_request(request)
        return failed_result(request, self.category, self.category == 'timeout',
                             'Simulated preview failure',
                             adapter=dict(name='failure-double', version='1.0.0'),
                             engine=dict(name='mock-no-renderer', version='1.0.0'))
