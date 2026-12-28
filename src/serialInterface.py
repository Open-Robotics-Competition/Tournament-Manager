try:
	from .games.liftoff.serial_interface import ArduinoInterface
except ImportError:
	from games.liftoff.serial_interface import ArduinoInterface