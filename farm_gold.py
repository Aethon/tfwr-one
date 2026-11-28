from common import *
from farm_common import *
from drones import *
import map
import contexts
import farm
import farm_context

DIR_OFFSETS = {
	East: (1, 0),
	West: (-1, 0),
	North: (0, 1),
	South: (0, -1)
}

DIR_OPPOSITES = {
	East: West,
	West: East,
	North: South,
	South: North
}

FACING_TO_COMPASS = {
	North: [ West, North, East ],
	East: [ North, East, South ],
	South: [ East, South, West ],
	West: [ South, West, North ]
}


def get_crop_costs(count, ctx):
	if count < 1:
		return NO_COSTS

	_, _, cx, cy, _ = contexts.get_area(ctx)
	plot_yield = get_unlock_yield(Unlocks.Treasure_Map)
	crop_yield = cx * cy * plot_yield * 300 # reuses
	crop_count = ceil(count / crop_yield)
	total_yield = crop_count * crop_yield

	required_weird = crop_count * 300 * max(cx, cy) * plot_yield # required weird scales with unlocks
	
	return crop_count, total_yield, { Items.Weird_Substance: farm.get_crop_costs(ctx, Items.Weird_Substance, count) }

# def get_item_costs(count):
# 	entity = Entities.Treasure
# 	crop_yield = farm.get_yield_for_item(item)

# 	if need == 0 or entity == None:
# 		return count, have, need, {}, need

# 	entity_cost = get_cost(entity)
# 	if len(entity_cost) == 0:
# 		return count, have, need, {}, need

# 	component_costs = {}
# 	total = need
# 	need_after_yield = need / crop_yield
# 	for component_item in entity_cost:
# 		component_count = entity_cost[component_item]
# 		component_cost_tree = get_item_costs(component_item, need_after_yield * component_count, inventory)
# 		component_costs[component_item] = component_cost_tree
# 		_, _, _, _, sub_total = component_cost_tree
# 		total += sub_total

# 	return count, have, need, component_costs, total

# def _move_next(plot, path, visited, patrol_route):	

# 	for dir in [East, West, North, South]:
# 		if not can_move(dir):
# 			continue

# 		dx, dy = DIR_OFFSETS[dir]
# 		dir_pos = (get_pos_x() + dx, get_pos_y() + dy)
# 		if dir_pos in visited:
# 			continue

# 		plot[dir] = []
# 		move(dir)
# 		patrol_route.append(dir)
# 		path.append(DIR_OPPOSITES[dir])
# 		visited[dir_pos] = { "count": 0, path: []}
# 		return True
	
# 	return False

# def _map_patrol_route():
# 	patrol_route = []
# 	visited = {}
# 	path = []
# 	pos = (get_pos_x(), get_pos_y())
# 	visited[pos] = { "facing": North }
# 	facing = North
# 	while True:

# 		# move outward
# 		while True:
# 			plot = visited[pos]
# 			if not _move_next(plot, path, visited, patrol_route):
# 				break

# 		# retreat
# 		if len(path) == 0:
# 			break
# 		retreat_dir = path.pop()
# 		move(retreat_dir)
# 		patrol_route.append(retreat_dir)

# 	return patrol_route

def _update_state(state, drone = None):
	plots = state["plots"]
	drone_count = state["drone_count"]
	if drone != None:
		state["drone_count"] = state["drone_count"] - 1
		state["drones"].append(drone)
	goal_patrol = ceil(plots / drone_count)
	state["min_patrol"] = ceil(goal_patrol * 0.9)
	state["max_patrol"] = ceil(goal_patrol * 1.1)
	
def _make_find_treasure(patrol_route, state):
	weird_amount = state["weird"]
	if len(patrol_route) == 0:
		patrol_route.append(None)

	def find_treasure():			
		in_maze = True
		while in_maze:
			for dir in patrol_route:
				if dir != None:
					move(dir)
				entity = get_entity_type()
				if entity == Entities.Treasure:
					if not use_item(Items.Weird_Substance, weird_amount): # out of weird or map exhausted
						harvest() # drop the maze
						has_maze = False
						break
				elif entity != Entities.Hedge: # maze is gone
					in_maze = False
					break

	return find_treasure

def _dispatch(route, state):
	drone = spawn_drone(_make_find_treasure(route, state))
	if drone == None:
		error("No drones")
	_update_state(state, drone)

def _dispatch_longest_path(paths, state):
	length = 0
	index = None
	for i in range(0, len(paths)):
		c, _, _ = paths[i]
		if c > length:
			length = c
			index = i
	
	_, entry_dir, route = paths.pop(i)

	# # determine the direction to the independent path
	# facing = route[0]

	# # remove the route parts that include the current plot
	# route.pop()
	# route.pop(0)

	move(entry_dir)
	_dispatch(route, state)
	move(DIR_OPPOSITES[entry_dir])

def _combine_paths(paths, entry_dir):
	route = []
	route_len = 1 # entry plot
	for path in paths:
		l, e, r = path
		route.append(e)
		route = route + r
		route.append(DIR_OPPOSITES[e])
		route_len = route_len + l

	return route_len, entry_dir, route

def _select_and_dispatch(paths, entry_dir, state):
	route_len = 0
	for path in paths:
		c, _, _ = path
		route_len = route_len + c

	# a single path, combined paths within the max patrol route length, or no more drones to dispatch
	extra = state["max_patrol"] - route_len
	if len(paths) == 1 or extra >= 0 or state["drone_count"] < 1:
		combined_path = _combine_paths(paths, entry_dir)

		length, _, route = combined_path
		if length >= state["min_patrol"] and state["drone_count"] > 0:
			_dispatch(route, state)
			return None

		return combined_path

	# The combined path length is too long for a single patrol =>
	# dispatch the longest path as an independent patrol
	_dispatch_longest_path(paths, state)

	# re-select the remaining paths
	result = _select_and_dispatch(paths, entry_dir, state)
	return result

# def _scout(dir, state):	
# 	paths = []
# 	for facing in FACING_TO_COMPASS[dir]:
# 		if not move(facing):
# 			continue
# 		sub = _scout(facing, state)
# 		move(DIR_OPPOSITES[facing])
# 		if sub != None:
# 			length, route = sub
# 			if len(route) == 0:
# 				error("0 length route")
# 			paths.append(sub)

# 	return _select_and_dispatch(paths, dir, state)

def _scout_loop(state):
	dir = North
	facing = 0
	paths = []
	back = South
	
	visited = set()
	x = get_pos_x()
	y = get_pos_y()

	stack = []
	result = None
	while True:
		visited.add((x,y))
		while facing < 3:
			facing_dir = FACING_TO_COMPASS[dir][facing]
			back = DIR_OPPOSITES[facing_dir]
			facing = facing + 1

			dx, dy = DIR_OFFSETS[facing_dir]
			nx = x + dx
			ny = y + dy
			if (nx, ny) in visited or not move(facing_dir):
				continue

			stack.append((dir, facing, x, y, back, paths))
			# call
			dir = facing_dir
			facing = 0
			x = nx
			y = ny
			# back is the same
			paths = []
			break
		
		if facing > 2:
			result = _select_and_dispatch(paths, dir, state)
			# return

			if len(stack) == 0:
				return result
			dir, facing, x, y, back, paths = stack.pop()
			move(back)
			if result != None:
				paths.append(result)


# def dispatch(maze_size, drone_count):

# 	goal_plots_per_drone = ceilmaze 
# 	patrol_route = []
# 	visited = {}
# 	path = []
# 	pos = (get_pos_x(), get_pos_y())
# 	visited[pos] = { "facing": North }
# 	facing = North



# 	while True:

# 		# move outward
# 		while True:
# 			plot = visited[pos]
# 			if not _move_next(plot, path, visited, patrol_route):
# 				break

# 		# retreat
# 		if len(path) == 0:
# 			break
# 		retreat_dir = path.pop()
# 		move(retreat_dir)
# 		patrol_route.append(retreat_dir)

# 	return patrol_route


def farm_crop(ctx, to_count):
	#if not farm_components(ctx, to_count):
#		return False
#	announce_crop(Items.Gold, to_count)
	change_hat(Hats.Wizard_Hat)

	_, _, cx, cy, _ = contexts.get_area(ctx)
	n = min(cx, cy)
	weird_amount = n * get_unlock_yield(Unlocks.Mazes)
	plots = n ** 2
	drones = []
	state = {
		"weird": weird_amount,
		"plots": plots,
		"drone_count": 31,
		"drones": drones
	}
	_update_state(state)

	plant(Entities.Bush)
	use_item(Items.Water)

	while not can_harvest():
		do_a_flip()
	use_item(Items.Weird_Substance, weird_amount)
	
	rest = _scout_loop(state)
	if rest != None:
		_, _, mine = rest
		_make_find_treasure(mine, state)()

	wait_for_all(drones)

# 	start_gold = num_items(Items.Gold)
# 	while True:
# 		plant(Entities.Bush)
# 		use_item(Items.Water)

# 		while not can_harvest():
# 			do_a_flip()
# 		use_item(Items.Weird_Substance, weird_amount)

# 		patrol_route = _map_patrol_route()

# 		drone_count = 31
# 		spacing = ceil(len(patrol_route) / drone_count)	
# 		dispatch_path = []
# 		for i in range(0, ceil(spacing / 2)):
# 			dir = patrol_route[i]
# 			dispatch_path.insert(i, DIR_OPPOSITES[dir])
# 			dispatch_path.insert(i, dir)

# 		drones = []
# 		for _ in range(0, drone_count):
# 			for dir in dispatch_path:
# 				move(dir)
# 			drones.append(spawn_drone(_make_find_treasure(patrol_route, weird_amount)))

# 		total_treasures = 0
# 		for drone in drones:
# 			total_treasures = total_treasures + wait_for(drone)

# 	#	if num_items(Items.Gold) >= to_count:
# #			break
# 		break

# 	gain = start_gold - num_items(Items.Gold)

# 	error("treasures: " + total_treasures + ", gold: " + gain)
	return True
		



