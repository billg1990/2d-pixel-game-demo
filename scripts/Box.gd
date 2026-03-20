extends CharacterBody2D

const TILE_SIZE: int = 16
const MOVE_DURATION: float = 0.15

var _tween: Tween


func _ready() -> void:
	add_to_group("boxes")


# Attempts to push the box one tile in dir.
# Returns true if the push succeeded, false if blocked.
func push(dir: Vector2) -> bool:
	var target := position + dir * TILE_SIZE

	# Check for walls at the box's target cell.
	for wall in get_tree().get_nodes_in_group("walls"):
		if wall.position.distance_to(target) < 1.0:
			return false

	# Check for another box at the box's target cell.
	for other_box in get_tree().get_nodes_in_group("boxes"):
		if other_box == self:
			continue
		if other_box.position.distance_to(target) < 1.0:
			return false

	# Move is valid — tween to target, then notify World to check win.
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "position", target, MOVE_DURATION) \
		.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_callback(func() -> void: get_parent().check_win())

	return true
