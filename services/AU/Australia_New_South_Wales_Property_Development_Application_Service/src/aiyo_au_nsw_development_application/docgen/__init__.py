"""Compose the internal drawing index, register and preflight evidence."""
from dataclasses import asdict
from hashlib import sha256
import json

from aiyo_au_nsw_development_application.docset.lodgement import check
from aiyo_au_nsw_development_application.docset.review import prepare


def build(pack, baseline, assets, drawings, fields, *, triggers=(), signoff=None):
    doc, draft = prepare(pack, baseline, triggers=triggers, as_of_year=int(pack.as_of[:4]))
    forms = dict(fields, site=pack.address.canonical)
    register = [dict(**asdict(a), status='MISSING' if not a.sha256 else
                     'READY' if a.sha256 == a.reviewed_hash else 'TBC') for a in assets]
    schedule = {a.id: [asdict(s) for s in drawings.sheets(a.id)] for a in assets if a.kind == 'drawing'}
    material = dict(revision=doc.revision, baseline=baseline.revision, forms=forms,
                    register=register, schedule=schedule)
    fingerprint = sha256(json.dumps(material, sort_keys=True).encode()).hexdigest()
    approval = signoff or {}
    if approval.get('revision') != fingerprint or not approval.get('review_ref', '').strip():
        approval = {}
    result = check(doc, assets, drawings, forms, format_review=approval.get('review_ref', ''),
                   resolved=approval.get('resolved', ()))
    return dict(**material, **result, review=draft, signoff=approval, package_revision=fingerprint,
                reports=[r for r in register if r['kind'] == 'report'],
                release_ready=False)
