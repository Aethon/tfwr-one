from common import *
from farm_common import *
import map
import areas
import contexts
import farm_context
import farm_carrots
import drones

MIN_POWER = 50000
MAX_POWER = 100000

NO_OVERPLANTS = [ Entities.Sunflower ]

def farm_components(ctx, to_count):
	total_plots_to_farm, final_count = calculate_plots_to_farm(ctx, to_count, Items.Power, Unlocks.Sunflowers, 8, False) # higher yield for harvesting in order
	if total_plots_to_farm < 1:
		return 0

	costs = get_cost(Entities.Sunflower)

	needed_carrots = costs[Items.Carrot] * total_plots_to_farm
	if not farm_carrots.farm_crop(ctx, needed_carrots, False):
		return -1
	
	return final_count

def plant_sunflower():
	if get_ground_type() != Grounds.Soil:
		till()
	return plant(Entities.Sunflower)

def _make_harvest_task(ctx, pat, hat):
	def harvest_area():
		if hat != None:
			change_hat(hat)
		
		def harvest_plot(ctx):
			while get_entity_type() == Entities.Sunflower and not can_harvest():
				pass
			harvest()
			return True
		
		return map.do_for_pattern(pat, harvest_plot, ctx)

	return harvest_area

def _make_plant_task(ctx, area, hat):
	block_ctx = contexts.create_override_slice(ctx, area)
	pat = map.create_serpentine_pattern(block_ctx)

	def plant_area():
		if hat != None:
			change_hat(hat)

		petals = []
		for i in range(7, 16):
			petals.append([])

		def plant_plot(_):
			plant_sunflower()
			p = measure()
			petals[p - 7].append((get_pos_x(), get_pos_y()))
			if p >= 13 and get_water() < 0.5 and num_items(Items.Water) > 0:
				use_item(Items.Water)
			return True

		if map.do_for_pattern(pat, plant_plot, ctx):
			return petals

		return None

	return plant_area

def farm_crop(ctx, to_count = None):
	final_count = farm_components(ctx, to_count)
	if final_count < 0:
		return False
	if final_count < 1:
		return True

	announce_crop(Items.Power, final_count)
	
	work_areas = areas.divide(map.get_area(), 4, 4, 32, True)
	direct_area = work_areas.pop()

	while True:
		
		# plant all
		work = []
		for drone_area in work_areas:
			work.append(_make_plant_task(ctx, drone_area, Hats.Sunflower_Hat))
		direct = [ _make_plant_task(ctx, direct_area, None) ]
		(drone_pats, direct_pats) = drones.run_work(work, direct)

		# for each max petal count, harvest
		for petals in range(15, 6, -1):
			p_index = petals - 7
			work = []	
			for p in drone_pats:
				work.append(_make_harvest_task(ctx, p[p_index], Hats.Sunflower_Hat))
			direct = [ _make_harvest_task(ctx, direct_pats[0][p_index], None)]
			drones.run_work(work, direct)

		# until the goal is achieved
		if num_items(Items.Power) >= final_count:
			return True
	
	return True

def check_power(ctx):
	have = num_items(Items.Power)
	if have < MIN_POWER:
		farm_crop(ctx, MAX_POWER)