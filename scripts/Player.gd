extends CharacterBody2D

const TILE_SIZE: int = 16
const MOVE_DURATION: float = 0.12

var _is_moving: bool = false
var _tween: Tween


func _unhandled_input(event: InputEvent) -> void:
	if _is_moving:
		return

	var dir := Vector2.ZERO
	if event.is_action_pressed("ui_right"):
		dir = Vector2.RIGHT
	elif event.is_action_pressed("ui_left"):
		dir = Vector2.LEFT
	elif event.is_action_pressed("ui_down"):
		dir = Vector2.DOWN
	elif event.is_action_pressed("ui_up"):
		dir = Vector2.UP

	if dir != Vector2.ZERO:
		_try_move(dir)


func _try_move(dir: Vector2) -> void:
	var target := position + dir * TILE_SIZE

	# Check for walls at target.
	for wall in get_tree().get_nodes_in_group("walls"):
		if wall.position.distance_to(target) < 1.0:
			return

	# Check for a box at target.
	for box in get_tree().get_nodes_in_group("boxes"):
		if box.position.distance_to(target) < 1.0:
			# Try to push it; if it can't move, cancel the whole move.
			if not box.push(dir):
				return
			break

	_move(target)


func _move(target: Vector2) -> void:
	_is_moving = true

	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "position", target, MOVE_DURATION) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_callback(func() -> void:
		_is_moving = false
		get_parent().check_win()
	)
