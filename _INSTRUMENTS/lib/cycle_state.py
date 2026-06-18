"""Generic JSONL cycle state machine.

Parameterized by (storage_dir, phases, transition_graph, precondition_fn).
Eliminates duplicate implementations across state_machine, transmutation_cycle, protocol_engine.
"""
from pathlib import Path
from typing import Callable, Optional
from .utils import utc_now_iso, append_jsonl, read_jsonl
import yaml


class GenericCycleState:
    def __init__(self, storage_dir: str, phases: list, transitions: dict,
                 precondition_fn: Optional[Callable] = None):
        self.storage_dir = storage_dir
        self.phases = phases
        self.transitions = transitions
        self.precondition_fn = precondition_fn

    def _state_dir(self, holon_path: Path) -> Path:
        return holon_path / self.storage_dir

    def _current_file(self, holon_path: Path) -> Path:
        return self._state_dir(holon_path) / '_current.yaml'

    def _event_file(self, holon_path: Path, cycle: str = '') -> Path:
        name = f'{cycle}_cycle.jsonl' if cycle else f'{self.storage_dir}.jsonl'
        return self._state_dir(holon_path) / name

    def get_current(self, holon_path: Path, phase_key: str = 'phase') -> dict:
        f = self._current_file(holon_path)
        if f.exists():
            try:
                return yaml.safe_load(f.read_text(encoding="utf-8")) or {}
            except Exception:
                pass
        return {phase_key: self.phases[0]}

    def transition(self, holon_path: Path, meta: dict, cycle: str, to_phase: str,
                   phase_key: str = 'phase', reason: str = '', agent: str = 'holos-cli',
                   dry_run: bool = False) -> tuple:
        logs = []
        if to_phase not in self.phases:
            return False, [f'Unknown phase: {to_phase}']
        current = self.get_current(holon_path, phase_key)
        from_phase = current.get(phase_key, self.phases[0])
        allowed = self.transitions.get(from_phase, [])
        if to_phase not in allowed:
            return False, [f'Invalid: {from_phase} -> {to_phase}. Allowed: {allowed}']
        if self.precondition_fn:
            errors = self.precondition_fn(meta, cycle, to_phase)
            if errors:
                return False, errors
        event = {'ts': utc_now_iso(), 'from': from_phase, 'to': to_phase, 'reason': reason, 'agent': agent}
        logs.append(f'{cycle}: {from_phase} -> {to_phase}')
        if not dry_run:
            current[phase_key] = to_phase
            current['updated_at'] = event['ts']
            sd = self._state_dir(holon_path)
            sd.mkdir(exist_ok=True)
            tmp = self._current_file(holon_path).with_suffix('.yaml.tmp')
            tmp.write_text(yaml.dump(current, default_flow_style=False, allow_unicode=True), encoding="utf-8")
            tmp.replace(self._current_file(holon_path))
            append_jsonl(self._event_file(holon_path, cycle), event)
        return True, logs

    def init(self, holon_path: Path, phase_key: str = 'phase') -> None:
        sd = self._state_dir(holon_path)
        sd.mkdir(exist_ok=True)
        f = self._current_file(holon_path)
        if not f.exists():
            state = {phase_key: self.phases[0], 'created_at': utc_now_iso()}
            f.write_text(yaml.dump(state, default_flow_style=False, allow_unicode=True), encoding="utf-8")

    def read_history(self, holon_path: Path, cycle: str = '') -> list:
        return read_jsonl(self._event_file(holon_path, cycle))
