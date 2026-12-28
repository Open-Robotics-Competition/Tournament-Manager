try:
	from . import games
except ImportError:
	import games


def create_controls(window, state: dict, font_name: str, flipped: bool = False):
	window.switch_to()
	return games.get_game().create_match_controls(window, state, font_name, flipped)