from common import *
from farm_common import *
import map
import areas
import contexts
import drones
import farm_context
import farm_hay
import farm_wood
import farm_power

NO_OVERPLANTS = [ ]

def farm_components(ctx, to_count, check_power = True):
	total_plots_to_farm, final_count = calculate_plots_to_farm(ctx, to_count, Items.Carrot, Unlocks.Carrots, 1, True)
	if total_plots_to_farm < 1:
		return 0

	if check_power:
		farm_power.check_power()

	costs = get_cost(Entities.Carrot)

	needed_hay = costs[Items.Hay] * total_plots_to_farm
	if not farm_hay.farm_crop(ctx, needed_hay, False):
		return -1

	needed_wood = costs[Items.Wood] * total_plots_to_farm
	if not farm_wood.farm_crop(ctx, needed_wood, False):
		return -1

	return final_count

def plant_carrots():
	if get_ground_type() != Grounds.Soil:
		till()
	return plant(Entities.Carrot)
	
def _make_farm_task(ctx, area, to_count, hat):
	block_ctx = contexts.create_override_slice(ctx, area)
	pat = map.create_serpentine_pattern(block_ctx)

	def farm_area():
		def farm_plot(_):
			if get_entity_type() != Entities.Carrot:
				harvest()
			else:
				harvest_with_companion(block_ctx, True, NO_OVERPLANTS)
			plant_crop(block_ctx, plant_carrots)
			return True

		if hat != None:
			change_hat(hat)

		while True:
			if not map.do_for_pattern(pat, farm_plot, block_ctx):
				return False

			# until the goal is achieved
			if num_items(Items.Carrot) >= to_count:
				return True

	return farm_area

def farm_crop(ctx, to_count = None, check_power = True):
	final_count = farm_components(ctx, to_count, check_power)
	if final_count < 0:
		return False
	if final_count < 1:
		return True

	announce_crop(Items.Carrot, final_count)

	work_areas = areas.divide(map.get_area(), 6, 6, 32, True)
	work = []
	for drone_area in work_areas:
		work.append(_make_farm_task(ctx, drone_area, final_count, Hats.Carrot_Hat))
	drones.run_work(work, None)

	return True
