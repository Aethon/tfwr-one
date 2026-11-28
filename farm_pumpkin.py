from common import *
import map
import drones
import areas
import contexts
import farm_context
import farm_carrots
import farm_power
from farm_common import *

NO_OVERPLANTS = [ Entities.Pumpkin ]

def farm_components(ctx, to_count):
	total_plots_to_farm, final_count = calculate_plots_to_farm(ctx, to_count, Items.Pumpkin, Unlocks.Pumpkins, 0.7, False) # reduced for failure rate (20% + breathing room)
	if total_plots_to_farm < 1:
		return 0

	farm_power.check_power(ctx)

	costs = get_cost(Entities.Pumpkin)

	needed_carrots = costs[Items.Carrot] * total_plots_to_farm
	if not farm_carrots.farm_crop(ctx, needed_carrots):
		return -1
	
	return final_count

def plant_pumpkin():
	if get_ground_type() != Grounds.Soil:
		till()
	return plant(Entities.Pumpkin)

def _make_farm_task(ctx, area, hat):
	block_ctx = contexts.create_override_slice(ctx, area)
	pat = map.create_serpentine_pattern(block_ctx)

	def farm_area():
		if hat != None:
			change_hat(hat)

		run_pat = pat
		while True:
			next_pat = []
			def farm_plot(_):
				if get_entity_type() == Entities.Pumpkin:
					if can_harvest():
						# all good; no need to come back
						return True
				else:        
					harvest() # harvest_with_companion(ctx, True, NO_OVERPLANTS)
					plant_crop(block_ctx, plant_pumpkin)
					
				# need to come back and check on it
				next_pat.append((get_pos_x(), get_pos_y()))
				return True

			if not map.do_for_pattern(run_pat, farm_plot, block_ctx):
				return False
			run_pat = next_pat
			if len(run_pat) == 0:
				return
			farm_context.set_water_to(block_ctx, 0.5) # only water on the cleanup passes

	return farm_area

def farm_crop(ctx, to_count):
	final_count = farm_components(ctx, to_count)
	if final_count < 0:
		return False
	if final_count < 1:
		return True

	announce_crop(Items.Pumpkin, final_count)

	work_areas = areas.divide(map.get_area(), 4, 4, 32, True)
	direct_area = work_areas.pop()

	while True:
		work = []
		for drone_area in work_areas:
			work.append(_make_farm_task(ctx, drone_area, Hats.Pumpkin_Hat))
		direct = [ _make_farm_task(ctx, direct_area, None) ]
		drones.run_work(work, direct)

		harvest()

		# until the goal is achieved
		if num_items(Items.Pumpkin) >= final_count:
			return True


	return True