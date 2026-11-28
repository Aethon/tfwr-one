from common import *
from farm_common import *
import map
import areas
import contexts
import drones
import farm_context
import farm_power

NO_OVERPLANTS = [ ]

def plant_grass():
	return plant(Entities.Grass)
	
def farm_plot(ctx):
	if get_entity_type() != Entities.Grass:
		harvest()
	else:
		harvest_with_companion(ctx, True, NO_OVERPLANTS)
	plant_crop(ctx, plant_grass)
	return True

def _make_farm_task(ctx, area, to_count, hat):
	block_ctx = contexts.create_override_slice(ctx, area)
	pat = map.create_serpentine_pattern(block_ctx)

	def farm_area():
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
	plots, final_count = calculate_plots_to_farm(ctx, to_count, Items.Hay, Unlocks.Grass, 1, True)
	if plots < 0:
		return False
	if plots < 1:
		return True

	if check_power:
		farm_power.check_power()

	announce_crop(Items.Hay, final_count)

	work_areas = areas.divide(map.get_area(), 6, 6, 32, True)
	work = []
	for drone_area in work_areas:
		work.append(_make_farm_task(ctx, drone_area, final_count, Hats.Straw_Hat))
	drones.run_work(work, None)

	return True