import time

try:
	from . import games, sound_effects
except ImportError:
	import games
	import sound_effects


def __getattr__(name):
	return getattr(games.get_game(), name)


def seconds_remaining(started_at: float, duration: int) -> int:
	return max(0, duration - int(time.monotonic() - started_at))


def start_timestamp() -> float:
	return time.monotonic()


def timer_text(state: dict, duration: int) -> str:
	if state["timer_state"] == 0:
		minutes, seconds = divmod(duration, 60)
		return f"{minutes}:{seconds:02d}"
	if state["timer_state"] == 2:
		return "0:00"

	remaining = seconds_remaining(state["timer_started_at"], duration)
	sound_effects.on_timer_tick(state, remaining)
	if remaining == 0:
		state["timer_state"] = 2
		return "0:00"
	minutes, seconds = divmod(remaining, 60)
	return f"{minutes}:{seconds:02d}"
