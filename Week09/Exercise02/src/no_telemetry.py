"""Turn off guardrails-ai's anonymous usage metrics for this code, without touching ~/.guardrailsrc.

guardrails-ai sends traces to its own server unless `enable_metrics=false` is set by
`guardrails configure`. Every Guard reloads that file, so the loader itself is patched here.
Import this module before creating any Guard (validators.py does it first).
"""
import dataclasses

from guardrails.classes import rc as _rc
from guardrails.settings import settings

_original_load = _rc.RC.load


def _load_without_metrics(cls, logger=None):
    return dataclasses.replace(_original_load(logger), enable_metrics=False)


_rc.RC.load = classmethod(_load_without_metrics)
settings.rc = _rc.RC.load()
