"""
nex_heal.middleware.tool_interceptor
Zero-friction decorators (sync + async) and shims for autonomous agent tool execution.
"""
from __future__ import annotations

import inspect
import json
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Union

from self_healing_pipeline_components.persistent_alias_cache import PersistentAliasCache
from self_healing_pipeline_components.tolerant_entity_proxy import TolerantEntityProxy, heal_entity


def heal_args(
    raw_args: Union[Dict[str, Any], str],
    target_function: Optional[Callable[..., Any]] = None,
    expected_parameters: Optional[List[str]] = None,
    scope: str = "default_tool",
    cache_path: Optional[Path] = None,
    cache: Optional[PersistentAliasCache] = None,
) -> TolerantEntityProxy:
    """
    Takes arbitrary, potentially mutated agent tool arguments and wraps them in a
    TolerantEntityProxy. Expected parameters can be inferred directly from a callable.
    """
    args_dict: Dict[str, Any] = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
    resolved_cache_path = cache_path or (cache.cache_file_path if cache else None)
    return heal_entity(raw_payload=args_dict, scope=scope, cache_path=resolved_cache_path)


def _resolve_kwargs(
    expected_params: List[str],
    kwargs: Dict[str, Any],
    scope: str,
    cache_path: Optional[Path],
) -> Dict[str, Any]:
    healed_kwargs = heal_entity(raw_payload=kwargs, scope=scope, cache_path=cache_path)
    resolved: Dict[str, Any] = {}
    for param in expected_params:
        try:
            resolved[param] = healed_kwargs[param]
        except KeyError:
            if param in kwargs:
                resolved[param] = kwargs[param]
    return resolved


def heal_tool(scope_prefix: str = "agent_tool", cache_path: Optional[Path] = None):
    """
    Decorator for sync and async tool dispatch functions. Transparently reconciles
    incoming arguments against the function's real parameter signature before invocation.
    """
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        sig = inspect.signature(fn)
        expected_params = list(sig.parameters.keys())
        scope = f"{scope_prefix}::{fn.__name__}"

        if inspect.iscoroutinefunction(fn):
            @wraps(fn)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                if kwargs:
                    resolved = _resolve_kwargs(expected_params, kwargs, scope, cache_path)
                    return await fn(*args, **resolved)
                return await fn(*args, **kwargs)
            return async_wrapper

        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            if kwargs:
                resolved = _resolve_kwargs(expected_params, kwargs, scope, cache_path)
                return fn(*args, **resolved)
            return fn(*args, **kwargs)
        return wrapper
    return decorator