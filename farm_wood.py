from common import *
from farm_common import *
import map
import areas
import contexts
import drones
import farm_context
import farm_hay
import farm_power

NO_OVERPLANTS = [ Entities.Tree ]

def plant_bush():
	return plant(Entities.Bush)
	
def plant_tree():
	return plant(Entities.Tree)

def _make_farm_task(ctx, area, to_count, hat):
	block_ctx = contexts.create_override_slice(ctx, area)
	farm_context.set_water_to(block_ctx, 0.75)
	pat = map.create_serpentine_pattern(block_ctx)

	def farm_area():
		def farm_plot(_):
			if (get_pos_x() + get_pos_y()) % 2 == 1:
				if get_entity_type() == Entities.Tree:
					harvest()
				return True
			
			et = get_entity_type()
			if harvest_with_companion(block_ctx, et != Entities.Tree, NO_OVERPLANTS):
				return plant_crop(block_ctx, plant_tree)
			return True

		if hat != None:
			change_hat(hat)

		while True:
			if not map.do_for_pattern(pat, farm_plot, block_ctx):
				return False

			# until the goal is achieved
			if num_items(Items.Wood) >= to_count:
				return True

	return farm_area

def farm_crop(ctx, to_count = None, check_power = True):
	plots, final_count = calculate_plots_to_farm(ctx, to_count, Items.Wood, Unlocks.Trees, 0.5, True) # yield 1/2 due to planting in checkerboard
	if plots < 1:
		return True
	
	if check_power:
		farm_power.check_power()

	announce_crop(Items.Wood, final_count)

	work_areas = areas.divide(map.get_area(), 6, 6, 32, True)
	work = []
	for drone_area in work_areas:
		work.append(_make_farm_task(ctx, drone_area, final_count, Hats.Tree_Hat))
	drones.run_work(work, None)

	return True