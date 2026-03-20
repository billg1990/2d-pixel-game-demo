extends Node2D

const TILE_SIZE: int = 16

const MAP: Array[String] = [
	"WWWWWWWWWW",
	"W........W",
	"W........W",
	"W.P.B..G.W",
	"W........W",
	"W........W",
	"W........W",
	"W........W",
	"WWWWWWWWWW",
]

var goal_pos: Vector2 = Vector2.ZERO
var _win_shown: bool = false

var _floor_texture: Texture2D = preload("res://assets/sprites/floor.png")
var _wall_texture: Texture2D = preload("res://assets/sprites/wall.png")
var _goal_texture: Texture2D = preload("res://assets/sprites/goal.png")
var _box_scene: PackedScene = preload("res://scenes/Box.tscn")


func _ready() -> void:
	_build_level()


func _build_level() -> void:
	for row in MAP.size():
		var line: String = MAP[row]
		for col in line.length():
			var ch: String = line[col]
			var center := Vector2(col * TILE_SIZE + 8, row * TILE_SIZE + 8)

			# Always place a floor tile underneath everything.
			_spawn_floor(center)

			match ch:
				"W":
					_spawn_wall(center)
				"P":
					$Player.position = center
				"B":
					_spawn_box(center)
				"G":
					goal_pos = center
					_spawn_goal(center)


func _spawn_floor(center: Vector2) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = _floor_texture
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.position = center
	add_child(sprite)
	# Keep floor tiles behind everything else.
	move_child(sprite, 0)


func _spawn_wall(center: Vector2) -> void:
	var body := StaticBody2D.new()
	body.position = center
	body.add_to_group("walls")

	var sprite := Sprite2D.new()
	sprite.texture = _wall_texture
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	body.add_child(sprite)

	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(TILE_SIZE, TILE_SIZE)
	shape.shape = rect
	body.add_child(shape)

	add_child(body)


func _spawn_box(center: Vector2) -> void:
	var box: CharacterBody2D = _box_scene.instantiate()
	box.position = center
	add_child(box)


func _spawn_goal(center: Vector2) -> void:
	var sprite := Sprite2D.new()
	sprite.texture = _goal_texture
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.position = center
	add_child(sprite)


func check_win() -> void:
	if _win_shown:
		return

	for box in get_tree().get_nodes_in_group("boxes"):
		if box.position.distance_to(goal_pos) < 1.0:
			_show_win()
			return


func _show_win() -> void:
	_win_shown = true

	var canvas := CanvasLayer.new()
	add_child(canvas)

	var label := Label.new()
	label.text = "You Win!"
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.set_anchors_preset(Control.PRESET_FULL_RECT)
	canvas.add_child(label)
