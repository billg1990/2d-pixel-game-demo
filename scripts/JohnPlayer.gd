extends Node2D

const SPEED: float = 80.0

const DIR_NAMES: Dictionary = {
	Vector2i( 0,  1): "south",
	Vector2i( 0, -1): "north",
	Vector2i( 1,  0): "east",
	Vector2i(-1,  0): "west",
	Vector2i( 1,  1): "south_east",
	Vector2i(-1,  1): "south_west",
	Vector2i( 1, -1): "north_east",
	Vector2i(-1, -1): "north_west",
}

@onready var _john: CharacterBody2D = $John
@onready var _sprite: AnimatedSprite2D = $John/AnimatedSprite2D

var _last_direction: String = "south"


func _physics_process(_delta: float) -> void:
	var input := _get_input_vector()

	if input != Vector2.ZERO:
		_john.velocity = input.normalized() * SPEED
		var dir := _vector_to_dir_name(input)
		_last_direction = dir
		_play_if_needed("walk_" + dir)
	else:
		_john.velocity = Vector2.ZERO
		_play_if_needed("idle_" + _last_direction)

	_john.move_and_slide()


func _get_input_vector() -> Vector2:
	var v := Vector2.ZERO
	if Input.is_action_pressed("ui_right"): v.x += 1.0
	if Input.is_action_pressed("ui_left"):  v.x -= 1.0
	if Input.is_action_pressed("ui_down"):  v.y += 1.0
	if Input.is_action_pressed("ui_up"):    v.y -= 1.0
	return v


func _vector_to_dir_name(v: Vector2) -> String:
	const THRESHOLD: float = 0.38   # sin(22.5°) — half-octant snap
	var ax := absf(v.x)
	var ay := absf(v.y)
	var xi := int(sign(v.x))
	var yi := int(sign(v.y))
	if ax < THRESHOLD * ay: xi = 0
	elif ay < THRESHOLD * ax: yi = 0
	return DIR_NAMES.get(Vector2i(xi, yi), "south")


func _play_if_needed(anim: String) -> void:
	if _sprite.animation != anim:
		_sprite.play(anim)
