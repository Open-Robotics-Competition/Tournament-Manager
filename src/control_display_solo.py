try:
	from . import games
except ImportError:
	import games


def create_controls(state: dict, font_name: str, window):
	return games.get_game().create_solo_controls(state, font_name, window)