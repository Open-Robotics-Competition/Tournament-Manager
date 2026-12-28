import pyglet

try:
	from . import games, season_logo
	from .scoring_common import timer_text
except ImportError:
	import games
	import season_logo
	from scoring_common import timer_text

RED = (166, 25, 25)
BLUE = (26, 30, 171)
GOLD = (255, 204, 0)
WHITE = (255, 255, 255)
RP_GREY = (90, 93, 98)
FIELD_WIDTH = 1920
FIELD_HEIGHT = 1080
TIMER_SECONDS = 120


def create_renderer(window, state: dict, font_name: str, app_state: dict | None = None):
	game = games.get_game()
	width = window.width
	height = window.height
	scale_x = width / FIELD_WIDTH
	scale_y = height / FIELD_HEIGHT
	radius = 30 * min(scale_x, scale_y)
	border = 15 * min(scale_x, scale_y)

	red_panel = pyglet.shapes.Rectangle(0, 0, width / 2 - 50 * scale_x, height, color=RED)
	blue_panel = pyglet.shapes.Rectangle(
		width / 2 + 50 * scale_x, 0, width / 2 - 50 * scale_x, height, color=BLUE
	)
	timer_frame = pyglet.shapes.RoundedRectangle(
		width * 0.25, height * 0.59, width * 0.5, height * 0.34,
		radius=radius, color=GOLD,
	)
	timer_face = pyglet.shapes.RoundedRectangle(
		width * 0.25 + border, height * 0.59 + border,
		width * 0.5 - 2 * border, height * 0.34 - 2 * border,
		radius=radius - border, color=(0, 0, 0),
	)
	logo_image = season_logo.load_image()
	logo_size = 600 * scale_y
	logo = season_logo.SeasonLogo(logo_image)
	logo.scale_x = logo_size / logo_image.width
	logo.scale_y = logo_size / logo_image.height
	logo.x = (width - logo_size) / 2
	logo.y = height * 0.3 - logo_size / 2

	score_font_size = int(height / 4 * 0.75)
	subscore_font_size = int(height / 16 * 0.75)
	red_label = pyglet.text.Label(
		"0", font_name=font_name, font_size=score_font_size, weight="bold",
		color=WHITE, anchor_x="center", anchor_y="center",
	)
	blue_label = pyglet.text.Label(
		"0", font_name=font_name, font_size=score_font_size, weight="bold",
		color=WHITE, anchor_x="center", anchor_y="center",
	)
	timer_label = pyglet.text.Label(
		"2:00", font_name=font_name, font_size=int(height / 3 * 0.75), weight="bold",
		color=WHITE, anchor_x="center", anchor_y="center",
	)
	# Placeholder match info for system testing; not sourced from a real schedule.
	match_number_label = pyglet.text.Label(
		"Q0", font_name=font_name, font_size=int(height / 16), weight="bold",
		color=WHITE, x=width * 0.02, y=height * 0.97,
		anchor_x="left", anchor_y="top",
	)
	red_teams_label = pyglet.text.Label(
		"TEAM A\nTEAM B", font_name=font_name, font_size=int(height / 32), weight="bold",
		color=WHITE, x=width * 0.125, y=height * 0.775,
		multiline=True, width=width * 0.2, align="center",
		anchor_x="center", anchor_y="center",
	)
	blue_teams_label = pyglet.text.Label(
		"TEAM C\nTEAM D", font_name=font_name, font_size=int(height / 32), weight="bold",
		color=WHITE, x=width * 0.875, y=height * 0.775,
		multiline=True, width=width * 0.2, align="center",
		anchor_x="center", anchor_y="center",
	)
	subscore_labels = []
	for team_key, team_x in (("red", width * 0.2), ("blue", width * 0.8)):
		for index, (title, _value) in enumerate(game.match_subscores(game.new_scores())):
			label = pyglet.text.Label(
				"", font_name=font_name, font_size=subscore_font_size, weight="bold",
				color=WHITE, x=team_x, y=height * (0.25 - index * 0.05),
				anchor_x="center", anchor_y="center",
			)
			subscore_labels.append((label, team_key, index))

	rp_box_gap = width * 0.01
	rp_count = len(game.RP_NAMES)
	rp_box_width = min(width * 0.115, (width * 0.38 - rp_box_gap * max(0, rp_count - 1)) / max(1, rp_count))
	rp_box_height = height * 0.07
	rp_center_y = height * 0.205
	rp_boxes = []
	for team_key, team_x in (("red", width * 0.2), ("blue", width * 0.8)):
		total_width = rp_box_width * len(game.RP_NAMES) + rp_box_gap * max(0, len(game.RP_NAMES) - 1)
		start_x = team_x - total_width / 2
		for index, title in enumerate(game.RP_NAMES):
			box_x = start_x + index * (rp_box_width + rp_box_gap)
			box_y = rp_center_y - rp_box_height / 2
			shape = pyglet.shapes.Rectangle(
				box_x, box_y, rp_box_width, rp_box_height, color=RP_GREY,
			)
			label = pyglet.text.Label(
				title, font_name=font_name, font_size=int(height * 0.022), weight="bold",
				color=WHITE, x=box_x + rp_box_width / 2, y=rp_center_y,
				anchor_x="center", anchor_y="center",
			)
			while label.content_width > rp_box_width * 0.9 and label.font_size > 1:
				label.font_size -= 1
			rp_boxes.append((shape, label, team_key, index))

	def team_name(team_id):
		for team in (app_state or {}).get("teams", ()):
			if team.eventID == team_id:
				return team.name
		return f"Unknown team {team_id}"

	def update_match_info():
		match = (app_state or {}).get("current_match")
		if match is None:
			match_number_label.text = "Q0"
			red_teams_label.text = "TEAM A\nTEAM B"
			blue_teams_label.text = "TEAM C\nTEAM D"
			return
		match_number_label.text = f"{match.match_type}{match.match_number}"
		red_teams_label.text = f"{team_name(match.red_team_1)}\n{team_name(match.red_team_2)}"
		blue_teams_label.text = f"{team_name(match.blue_team_1)}\n{team_name(match.blue_team_2)}"

	def draw():
		window.clear()
		red_panel.draw()
		blue_panel.draw()
		timer_frame.draw()
		timer_face.draw()
		logo.draw()
		for team_key, label, x in (
			("red", red_label, width * 0.2),
			("blue", blue_label, width * 0.8),
		):
			label.text = str(game.calc_match_score(state[team_key]))
			label.x = x
			label.y = height * 0.4
			label.draw()

		timer_label.text = timer_text(state, TIMER_SECONDS)
		timer_label.x = width * 0.5
		timer_label.y = height * 0.775
		timer_label.draw()
		update_match_info()
		match_number_label.draw()
		red_teams_label.draw()
		blue_teams_label.draw()
		for shape, label, team_key, index in rp_boxes:
			scores = state[team_key]
			met = game.rp_indicators(scores)[index][1]
			shape.color = GOLD if met else RP_GREY
			label.color = (20, 20, 20) if met else WHITE
			shape.draw()
			label.draw()
		if state["timer_state"] == 2:
			for label, team_key, index in subscore_labels:
				scores = state[team_key]
				title, value = game.match_subscores(scores)[index]
				label.text = f"{title}: {value}"
				label.draw()

	return draw

